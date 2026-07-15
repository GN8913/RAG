from contextlib import asynccontextmanager
from typing import Optional

import torch
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from transformers import AutoModelForSequenceClassification, AutoTokenizer

MODEL_DIR = "models"
EMBEDDING_MODEL_NAME = "bge-small-zh-v1.5"
RERANKER_MODEL_NAME = "bge-reranker-base"

embedding_model: Optional[SentenceTransformer] = None
reranker_model = None
reranker_tokenizer = None


def load_models():
    global embedding_model, reranker_model, reranker_tokenizer

    device = "cuda" if torch.cuda.is_available() else "cpu"

    embedding_model = SentenceTransformer(
        f"{MODEL_DIR}/{EMBEDDING_MODEL_NAME}", device=device
    )

    reranker_model = AutoModelForSequenceClassification.from_pretrained(
        f"{MODEL_DIR}/{RERANKER_MODEL_NAME}"
    ).to(device)
    reranker_model.eval()

    reranker_tokenizer = AutoTokenizer.from_pretrained(
        f"{MODEL_DIR}/{RERANKER_MODEL_NAME}"
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_models()
    yield


app = FastAPI(title="BGE Services", lifespan=lifespan)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "embedding_model": EMBEDDING_MODEL_NAME,
        "reranker_model": RERANKER_MODEL_NAME,
    }


# --- Embedding ---

class EmbeddingRequest(BaseModel):
    input: str | list[str]
    model: str = EMBEDDING_MODEL_NAME


class EmbeddingData(BaseModel):
    object: str = "embedding"
    index: int
    embedding: list[float]


class EmbeddingUsage(BaseModel):
    prompt_tokens: int
    total_tokens: int


class EmbeddingResponse(BaseModel):
    object: str = "list"
    data: list[EmbeddingData]
    model: str
    usage: EmbeddingUsage


@app.post("/v1/embeddings", response_model=EmbeddingResponse)
def embeddings(req: EmbeddingRequest):
    if embedding_model is None:
        raise HTTPException(status_code=503, detail="Embedding model not loaded")

    texts = [req.input] if isinstance(req.input, str) else req.input

    vectors = embedding_model.encode(
        texts, normalize_embeddings=True, show_progress_bar=False
    )

    total_tokens = sum(
        len(embedding_model.tokenize([t])["input_ids"][0]) for t in texts
    )

    return EmbeddingResponse(
        data=[
            EmbeddingData(index=i, embedding=vec.tolist())
            for i, vec in enumerate(vectors)
        ],
        model=EMBEDDING_MODEL_NAME,
        usage=EmbeddingUsage(prompt_tokens=total_tokens, total_tokens=total_tokens),
    )


# --- Reranking ---

class RerankRequest(BaseModel):
    query: str
    documents: list[str]
    top_k: Optional[int] = None
    return_documents: bool = False


class RerankResult(BaseModel):
    index: int
    score: float
    text: Optional[str] = None


class RerankResponse(BaseModel):
    results: list[RerankResult]


@app.post("/v1/rerank", response_model=RerankResponse)
def rerank(req: RerankRequest):
    if reranker_model is None or reranker_tokenizer is None:
        raise HTTPException(status_code=503, detail="Reranker model not loaded")

    if not req.documents:
        raise HTTPException(status_code=400, detail="documents must not be empty")

    pairs = [[req.query, doc] for doc in req.documents]

    with torch.no_grad():
        inputs = reranker_tokenizer(
            pairs, padding=True, truncation=True, return_tensors="pt"
        ).to(reranker_model.device)
        scores = reranker_model(**inputs).logits.squeeze(-1)

    results = [
        RerankResult(
            index=i,
            score=round(float(score), 6),
            text=req.documents[i] if req.return_documents else None,
        )
        for i, score in enumerate(scores)
    ]
    results.sort(key=lambda x: x.score, reverse=True)

    if req.top_k is not None:
        results = results[: req.top_k]

    return RerankResponse(results=results)
