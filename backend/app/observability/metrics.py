from prometheus_client import Counter, Histogram

# RAG requests
rag_requests_total = Counter(
    "rag_requests_total",
    "Total RAG requests",
    ["intent", "escalated", "status"],
)

# Request duration
rag_request_duration_seconds = Histogram(
    "rag_request_duration_seconds",
    "RAG request duration in seconds",
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 15.0, 30.0],
)

# Retrieval hit count
rag_retrieval_hit_count = Histogram(
    "rag_retrieval_hit_count",
    "Number of documents retrieved",
    buckets=[0, 5, 10, 15, 20, 30, 40],
)

# Confidence score distribution
rag_confidence_score = Histogram(
    "rag_confidence_score",
    "RAG confidence score distribution",
    buckets=[0.1, 0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 1.0],
)

# LLM tokens
llm_tokens_total = Counter(
    "llm_tokens_total",
    "Total LLM tokens consumed",
    ["type"],
)

# LLM fallback count
llm_fallback_total = Counter(
    "llm_fallback_total",
    "Total LLM fallback events",
)

# Rate limit hits
rate_limit_hits_total = Counter(
    "rate_limit_hits_total",
    "Total rate limit hits",
)

# Work orders
work_order_created_total = Counter(
    "work_order_created_total",
    "Total work orders created",
    ["urgency"],
)
