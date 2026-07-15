import jieba
from langchain.schema import Document
from rank_bm25 import BM25Okapi


class BM25Retriever:
    def __init__(self):
        self._docs: list[Document] = []
        self._tokenized_corpus: list[list[str]] = []
        self._bm25: BM25Okapi | None = None

    def index(self, docs: list[Document]) -> None:
        self._docs = docs
        self._tokenized_corpus = [jieba.lcut(doc.page_content) for doc in docs]
        self._bm25 = BM25Okapi(self._tokenized_corpus)

    def search(self, query: str, k: int = 20) -> list[tuple[Document, float]]:
        if self._bm25 is None:
            return []

        tokenized_query = jieba.lcut(query)
        scores = self._bm25.get_scores(tokenized_query)

        # rank by score descending
        indexed_scores = list(enumerate(scores))
        indexed_scores.sort(key=lambda x: x[1], reverse=True)

        results: list[tuple[Document, float]] = []
        for idx, score in indexed_scores[:k]:
            if score > 0:
                results.append((self._docs[idx], float(score)))

        return results


_bm25_retriever: BM25Retriever | None = None


def get_bm25_retriever() -> BM25Retriever:
    global _bm25_retriever
    if _bm25_retriever is None:
        _bm25_retriever = BM25Retriever()
    return _bm25_retriever
