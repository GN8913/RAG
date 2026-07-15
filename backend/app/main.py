import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from app.api.v1.router import router as v1_router
from app.core.logging_config import setup_logging
from app.observability.otel_setup import setup_otel
from app.services.bm25_retriever import get_bm25_retriever
from app.services.document_loader import load_all_seed_data
from app.services.splitter import create_splitter
from app.services.vector_store import (
    collection_exists,
    create_collection,
    index_documents,
)

setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_otel()

    logger.info("Loading seed data...")
    docs = load_all_seed_data()
    splitter = create_splitter()
    chunks = splitter.split_documents(docs)
    logger.info(f"Split into {len(chunks)} chunks")

    if not collection_exists():
        logger.info("Creating Qdrant collection...")
        create_collection()

    logger.info("Indexing documents into Qdrant...")
    index_documents(chunks)
    logger.info(f"Indexed {len(chunks)} chunks in Qdrant")

    logger.info("Building BM25 index...")
    bm25 = get_bm25_retriever()
    bm25.index(chunks)
    logger.info("BM25 index built")

    yield


app = FastAPI(
    title="TCM RAG Customer Service",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Prometheus metrics endpoint
instrumentator = Instrumentator()
instrumentator.instrument(app).expose(app)

app.include_router(v1_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
