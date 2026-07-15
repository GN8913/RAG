import json
import logging

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from app.api.deps import get_client_ip
from app.schemas.chat import ChatRequest, ChatResponse, SourceDoc, WorkOrderInfo
from app.services.patient_service import get_patient
from app.services.rag_pipeline import AnswerResult, answer
from app.services.rate_limiter import check_rate_limit

logger = logging.getLogger(__name__)

router = APIRouter()


def _check_limit(request: Request) -> None:
    ip = get_client_ip(request)
    if not check_rate_limit(ip):
        raise HTTPException(status_code=429, detail="请求过于频繁，请稍后再试")


def _to_response(result: AnswerResult) -> ChatResponse:
    return ChatResponse(
        answer=result.answer,
        sources=[
            SourceDoc(
                content=s.content,
                source_type=s.source_type,
                source_id=s.source_id,
                score=s.score,
            )
            for s in result.sources
        ],
        confidence=result.confidence,
        intent=result.intent,
        needs_escalation=result.needs_escalation,
        work_order=WorkOrderInfo(
            category=result.work_order.category,
            urgency=result.work_order.urgency,
            reply_draft=result.work_order.reply_draft,
        ) if result.work_order else None,
        error=result.error,
    )


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, request: Request):
    _check_limit(request)
    ip = get_client_ip(request)
    logger.info(f"Chat request from {ip}, question_len={len(req.question)}")

    profile = None
    if req.patient_id:
        profile = get_patient(req.patient_id)

    result = answer(req.question, patient_profile=profile)

    if result.error and not result.answer:
        raise HTTPException(status_code=500, detail="LLM服务暂时不可用")

    return _to_response(result)


@router.post("/chat/stream")
async def chat_stream(req: ChatRequest, request: Request):
    _check_limit(request)
    ip = get_client_ip(request)
    logger.info(f"Stream chat request from {ip}")

    profile = None
    if req.patient_id:
        profile = get_patient(req.patient_id)

    result = answer(req.question, patient_profile=profile)

    async def event_stream():
        # send tokens one by one as SSE events
        for char in result.answer:
            yield f"data: {json.dumps({'type': 'token', 'data': char})}\n\n"
        # send sources
        yield f"data: {json.dumps({'type': 'sources', 'data': [s.model_dump() for s in _to_response(result).sources]})}\n\n"
        # send work_order if escalated
        if result.work_order:
            yield f"data: {json.dumps({'type': 'work_order', 'data': {'category': result.work_order.category, 'urgency': result.work_order.urgency}})}\n\n"
        # done
        yield f"data: {json.dumps({'type': 'done', 'data': {'confidence': result.confidence, 'needs_escalation': result.needs_escalation}})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
