from langchain.schema import Document

from app.config import settings
from app.services.bm25_retriever import get_bm25_retriever
from app.services.vector_store import similarity_search_with_score


def _normalize_scores(results: list[tuple[Document, float]]) -> list[tuple[Document, float]]:
    if not results:
        return results
    scores = [s for _, s in results]
    min_s, max_s = min(scores), max(scores)
    if max_s == min_s:
        return [(doc, 0.5) for doc, _ in results]
    return [(doc, (s - min_s) / (max_s - min_s)) for doc, s in results]


def hybrid_search(query: str, k: int | None = None) -> list[tuple[Document, float]]:
    if k is None:
        k = settings.top_k_retrieval

    vector_results = similarity_search_with_score(query, k=k)
    bm25 = get_bm25_retriever()
    bm25_results = bm25.search(query, k=k)

    norm_vector = _normalize_scores(vector_results)
    norm_bm25 = _normalize_scores(bm25_results)

    combined: dict[str, tuple[Document, float]] = {}

    for doc, score in norm_vector:
        key = doc.metadata.get("source_id", "") + doc.page_content[:100]
        combined[key] = (doc, 0.6 * score)

    for doc, score in norm_bm25:
        key = doc.metadata.get("source_id", "") + doc.page_content[:100]
        if key in combined:
            existing_doc, existing_score = combined[key]
            combined[key] = (existing_doc, existing_score + 0.4 * score)
        else:
            combined[key] = (doc, 0.4 * score)

    ranked = sorted(combined.values(), key=lambda x: x[1], reverse=True)
    return ranked[:k]
