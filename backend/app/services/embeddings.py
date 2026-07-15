import httpx

from app.config import settings

BGE_QUERY_PREFIX = "为这个句子生成表示以用于检索相关文章："


class BgeEmbeddings:
    """HTTP client for bge-services /v1/embeddings, compatible with LangChain."""

    def __init__(self):
        self._base = settings.bge_service_url.rstrip("/")

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([text])[0]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        resp = httpx.post(
            f"{self._base}/v1/embeddings",
            json={"input": texts},
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()["data"]
        data.sort(key=lambda x: x["index"])
        return [d["embedding"] for d in data]


def create_embeddings() -> BgeEmbeddings:
    return BgeEmbeddings()
