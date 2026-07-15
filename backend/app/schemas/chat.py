from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    patient_id: str | None = None
    session_id: str | None = None


class SourceDoc(BaseModel):
    content: str
    source_type: str
    source_id: str
    score: float


class WorkOrderInfo(BaseModel):
    category: str
    urgency: str
    reply_draft: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceDoc]
    confidence: float
    intent: str
    needs_escalation: bool = False
    work_order: WorkOrderInfo | None = None
    error: str | None = None
