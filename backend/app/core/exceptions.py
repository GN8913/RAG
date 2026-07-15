class RAGException(Exception):
    """Base exception for RAG service."""


class VectorStoreUnavailableError(RAGException):
    """Qdrant connection error."""


class LLMTimeoutError(RAGException):
    """LLM request timeout."""


class LLMError(RAGException):
    """LLM general error."""
