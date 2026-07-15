import logging

from fastapi import APIRouter

from app.services.document_loader import load_all_seed_data
from app.services.splitter import create_splitter
from app.services.vector_store import collection_exists, create_collection, index_documents

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/reindex")
async def reindex():
    logger.info("Admin: triggering reindex")
    docs = load_all_seed_data()
    splitter = create_splitter()
    chunks = splitter.split_documents(docs)

    if not collection_exists():
        create_collection()

    index_documents(chunks)
    from app.services.bm25_retriever import get_bm25_retriever
    get_bm25_retriever().index(chunks)

    return {"status": "ok", "chunks": len(chunks)}


@router.get("/stats")
async def stats():
    from app.services.vector_store import get_client
    from app.config import settings
    client = get_client()
    info = client.get_collection(settings.qdrant_collection)
    return {
        "collection": settings.qdrant_collection,
        "vectors_count": info.vectors_count,
        "points_count": info.points_count,
    }
