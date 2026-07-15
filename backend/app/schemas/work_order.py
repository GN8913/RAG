from datetime import datetime

from pydantic import BaseModel


class WorkOrderCreate(BaseModel):
    question: str
    patient_id: str | None = None
    category: str = "一般咨询"
    ai_answer: str = ""
    ai_confidence: float = 0.0


class WorkOrderResponse(BaseModel):
    id: str
    patient_id: str | None
    patient_name: str
    category: str
    question: str
    ai_answer: str
    ai_confidence: float
    reply_draft: str
    urgency: str
    status: str
    created_at: str
    assigned_to: str | None


class WorkOrderList(BaseModel):
    items: list[WorkOrderResponse]
    total: int
