import uuid
from collections.abc import Sequence

from langchain.schema import Document
from langchain_community.vectorstores import Qdrant
from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels

from app.config import settings
from app.services.embeddings import BGE_QUERY_PREFIX, create_embeddings

_client: QdrantClient | None = None
_vector_store: Qdrant | None = None
_all_documents: list[Document] = []


def get_client() -> QdrantClient:
    global _client
    if _client is None:
        _client = QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)
    return _client


def get_vector_store() -> Qdrant:
    global _vector_store
    if _vector_store is None:
        embeddings = create_embeddings()
        client = get_client()
        _vector_store = Qdrant(
            client=client,
            collection_name=settings.qdrant_collection,
            embeddings=embeddings,
        )
    return _vector_store


def get_all_documents() -> list[Document]:
    return _all_documents


def collection_exists() -> bool:
    client = get_client()
    collections = client.get_collections()
    return any(
        c.name == settings.qdrant_collection for c in collections.collections
    )


def create_collection() -> None:
    client = get_client()
    client.create_collection(
        collection_name=settings.qdrant_collection,
        vectors_config=qmodels.VectorParams(
            size=384,
            distance=qmodels.Distance.COSINE,
        ),
    )


def index_documents(docs: list[Document]) -> None:
    global _all_documents
    _all_documents = docs

    client = get_client()
    embeddings = create_embeddings()

    points = []
    for doc in docs:
        vector = embeddings.embed_query(doc.page_content)
        point_id = str(uuid.uuid4())
        points.append(
            qmodels.PointStruct(
                id=point_id,
                vector=vector,
                payload={
                    "text": doc.page_content,
                    "source_type": doc.metadata.get("source_type", ""),
                    "source_id": doc.metadata.get("source_id", ""),
                    **{k: v for k, v in doc.metadata.items() if k not in ("source_type", "source_id")},
                },
            )
        )

    # upsert in batches
    batch_size = 16
    for i in range(0, len(points), batch_size):
        batch = points[i : i + batch_size]
        client.upsert(
            collection_name=settings.qdrant_collection,
            points=batch,
        )


def similarity_search_with_score(query: str, k: int = 20) -> list[tuple[Document, float]]:
    vs = get_vector_store()
    # BGE models need query prefix for retrieval
    prefixed_query = f"{BGE_QUERY_PREFIX}{query}"
    return vs.similarity_search_with_score(prefixed_query, k=k)


def search_faq(query: str, k: int = 3) -> list[tuple[Document, float]]:
    vs = get_vector_store()
    prefixed_query = f"{BGE_QUERY_PREFIX}{query}"
    return vs.similarity_search_with_score(
        prefixed_query,
        k=k,
        filter=qmodels.Filter(
            must=[qmodels.FieldCondition(key="source_type", match=qmodels.MatchValue(value="faq"))]
        ),
    )
