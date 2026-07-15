from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Qdrant
    qdrant_host: str = "qdrant"
    qdrant_port: int = 6333
    qdrant_collection: str = "tcm_knowledge"

    # Redis
    redis_url: str = "redis://redis:6379/0"

    # BGE Services (separate container)
    bge_service_url: str = "http://bge-services:8000"

    # DeepSeek LLM
    deepseek_api_key: str = "your-deepseek-api-key"
    deepseek_model: str = "deepseek-chat"
    deepseek_base_url: str = "https://api.deepseek.com/v1"

    # RAG
    chunk_size: int = 500
    chunk_overlap: int = 50
    top_k_retrieval: int = 20
    top_k_rerank: int = 5
    confidence_threshold: float = 0.7
    faq_similarity_threshold: float = 0.9

    # Rate limit
    rate_limit_per_minute: int = 10

    # Feishu
    feishu_webhook_url: str = ""

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
