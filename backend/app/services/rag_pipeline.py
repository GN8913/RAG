import logging
import time
from dataclasses import dataclass, field

from app.config import settings
from app.observability.langchain_callback import RAGPipelineTracer
from app.observability.metrics import (
    llm_fallback_total,
    llm_tokens_total,
    rag_confidence_score,
    rag_request_duration_seconds,
    rag_requests_total,
    rag_retrieval_hit_count,
    work_order_created_total,
)
from app.services.hybrid_retriever import hybrid_search
from app.services.llm_service import generate
from app.services.prompt_builder import build_faq_prompt, build_prompt
from app.services.reranker import rerank
from app.services.vector_store import search_faq

logger = logging.getLogger(__name__)


@dataclass
class SourceDoc:
    content: str
    source_type: str
    source_id: str
    score: float


@dataclass
class WorkOrderDraft:
    category: str
    urgency: str
    reply_draft: str


@dataclass
class AnswerResult:
    answer: str
    sources: list[SourceDoc] = field(default_factory=list)
    confidence: float = 0.0
    intent: str = ""
    fast_path: bool = False
    needs_escalation: bool = False
    work_order: WorkOrderDraft | None = None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    error: str | None = None


_URGENCY_KEYWORDS = {
    "投诉": ["投诉", "不满", "投诉你们", "退款", "赔偿", "态度差"],
    "过敏": ["过敏", "起疹子", "红肿", "发痒", "呼吸困难"],
    "加重": ["加重了", "更疼", "更严重", "严重了", "吐血", "昏倒"],
    "出血": ["出血", "流血", "便血", "咳血"],
}


def _classify_urgency(question: str, category: str) -> str:
    if category == "投诉":
        return "高"
    for urgency, keywords in _URGENCY_KEYWORDS.items():
        for kw in keywords:
            if kw in question:
                return "高"
    return "低"


def _classify_category(question: str, intent: str) -> str:
    if intent == "faq_medicine" or "药" in question or "吃" in question:
        return "药物咨询"
    if "预约" in question or "挂号" in question or "改约" in question:
        return "预约问题"
    if "投诉" in question or "不满" in question:
        return "投诉"
    if "症状" in question or "不舒服" in question or "疼" in question or "难受" in question:
        return "症状问诊"
    return "一般咨询"


def _compute_confidence(rerank_scores: list[float], answer: str) -> float:
    if not rerank_scores:
        return 0.3
    avg_score = sum(rerank_scores) / len(rerank_scores)
    length_penalty = min(len(answer) / 100, 1.0)
    fallback_phrases = ["转接人工", "无法回答", "不确定", "建议您到"]
    fallback_penalty = 0.8 if any(p in answer for p in fallback_phrases) else 1.0
    confidence = avg_score * 0.6 + length_penalty * 0.4
    confidence *= fallback_penalty
    return round(min(confidence, 1.0), 4)


def answer(question: str, patient_profile: dict | None = None) -> AnswerResult:
    start_time = time.time()
    tracer = RAGPipelineTracer()

    # Step 1: Intent classification via FAQ similarity
    tracer.start_step("intent_classify")
    faq_results = search_faq(question, k=1)
    tracer.end_step("intent_classify", {"faq_match": bool(faq_results)})

    if faq_results and faq_results[0][1] > settings.faq_similarity_threshold:
        faq_doc, faq_score = faq_results[0]
        tracer.start_step("llm_generate_faq")
        try:
            system, user_msg = build_faq_prompt(question, faq_doc.page_content)
            llm_result = generate(system, user_msg)
            tracer.end_step("llm_generate_faq")

            duration = time.time() - start_time
            rag_requests_total.labels(intent="faq", escalated="false", status="success").inc()
            rag_request_duration_seconds.observe(duration)
            rag_confidence_score.observe(faq_score)
            llm_tokens_total.labels(type="prompt").inc(llm_result.prompt_tokens)
            llm_tokens_total.labels(type="completion").inc(llm_result.completion_tokens)

            return AnswerResult(
                answer=llm_result.text,
                sources=[SourceDoc(
                    content=faq_doc.page_content[:200],
                    source_type=faq_doc.metadata.get("source_type", "faq"),
                    source_id=faq_doc.metadata.get("source_id", ""),
                    score=faq_score,
                )],
                confidence=faq_score,
                intent="faq",
                fast_path=True,
                prompt_tokens=llm_result.prompt_tokens,
                completion_tokens=llm_result.completion_tokens,
            )
        except Exception as e:
            logger.warning(f"LLM failed on FAQ fast path, falling back: {e}")
            tracer.end_step_error("llm_generate_faq", str(e))

    # Step 2: Hybrid retrieval
    tracer.start_step("hybrid_retrieve")
    hybrid_results = hybrid_search(question)
    docs = [doc for doc, _ in hybrid_results]
    tracer.end_step("hybrid_retrieve", {"retrieved_count": len(docs)})
    rag_retrieval_hit_count.observe(len(docs))

    # Step 3: Rerank
    tracer.start_step("rerank")
    reranked = rerank(question, docs)
    tracer.end_step("rerank", {"reranked_count": len(reranked)})

    # Step 4: Build prompt
    top_docs = [doc for doc, _ in reranked]
    system, user_msg = build_prompt(question, top_docs, patient_profile)

    # Step 5: LLM generation with fallback
    tracer.start_step("llm_generate")
    try:
        llm_result = generate(system, user_msg)
        answer_text = llm_result.text
        prompt_tokens = llm_result.prompt_tokens
        completion_tokens = llm_result.completion_tokens
        error = None
        tracer.end_step("llm_generate")
        llm_tokens_total.labels(type="prompt").inc(prompt_tokens)
        llm_tokens_total.labels(type="completion").inc(completion_tokens)
    except Exception as e:
        logger.error(f"LLM generation failed: {e}")
        tracer.end_step_error("llm_generate", str(e))
        llm_fallback_total.inc()
        if faq_results:
            answer_text = faq_results[0][0].page_content
        else:
            answer_text = "抱歉，系统暂时无法处理您的请求，已为您转接人工客服。"
        prompt_tokens = 0
        completion_tokens = 0
        error = str(e)

    # Step 6: Confidence assessment
    tracer.start_step("confidence_assess")
    rerank_scores = [score for _, score in reranked]
    confidence = _compute_confidence(rerank_scores, answer_text)
    tracer.end_step("confidence_assess", {"confidence": confidence})
    rag_confidence_score.observe(confidence)

    # Step 7: Escalation check
    needs_escalation = confidence < settings.confidence_threshold
    intent = "faq" if faq_results and faq_results[0][1] > 0.7 else "general"
    work_order = None
    if needs_escalation:
        category = _classify_category(question, intent)
        urgency = _classify_urgency(question, category)
        work_order = WorkOrderDraft(
            category=category,
            urgency=urgency,
            reply_draft=answer_text[:200],
        )
        work_order_created_total.labels(urgency=urgency).inc()

    duration = time.time() - start_time
    status = "error" if error else "success"
    rag_requests_total.labels(intent=intent, escalated=str(needs_escalation).lower(), status=status).inc()
    rag_request_duration_seconds.observe(duration)

    sources = [
        SourceDoc(
            content=doc.page_content[:200],
            source_type=doc.metadata.get("source_type", ""),
            source_id=doc.metadata.get("source_id", ""),
            score=score,
        )
        for doc, score in reranked
    ]

    return AnswerResult(
        answer=answer_text,
        sources=sources,
        confidence=confidence,
        intent=intent,
        needs_escalation=needs_escalation,
        work_order=work_order,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        error=error,
    )
