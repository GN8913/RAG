FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir \
    fastapi==0.110.0 \
    uvicorn[standard]==0.27.1 \
    langchain==0.1.13 \
    langchain-community==0.0.30 \
    qdrant-client==1.8.0 \
    sentence-transformers==2.5.1 \
    transformers==4.38.2 \
    torch==2.2.1 \
    rank-bm25==0.2.2 \
    redis==5.0.1 \
    jieba==0.42.1 \
    pydantic-settings==2.1.0 \
    httpx==0.27.0 \
    structlog==24.1.0 \
    celery[redis]==5.3.6 \
    prometheus-fastapi-instrumentator==6.1.0 \
    opentelemetry-api==1.22.0 \
    opentelemetry-sdk==1.22.0 \
    opentelemetry-exporter-otlp==1.22.0 \
    opentelemetry-instrumentation-fastapi==0.43b0 \
    prometheus-client==0.19.0

ENV HF_HUB_CACHE=/app/.cache/huggingface
ENV PYTHONUNBUFFERED=1

EXPOSE 8080
