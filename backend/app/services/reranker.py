import httpx
from langchain.schema import Document

from app.config import settings


def rerank(query: str, docs: list[Document], top_k: int | None = None) -> list[tuple[Document, float]]:
    if top_k is None:
        top_k = settings.top_k_rerank
    if not docs:
        return []

    resp = httpx.post(
        f"{settings.bge_service_url.rstrip('/')}/v1/rerank",
        json={
            "query": query,
            "documents": [doc.page_content for doc in docs],
            "top_k": top_k,
            "return_documents": False,
        },
        timeout=60,
    )
    resp.raise_for_status()
    results = resp.json()["results"]

    ranked = [(docs[r["index"]], r["score"]) for r in results]
    return ranked
