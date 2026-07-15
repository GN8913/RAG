from fastapi import APIRouter

from app.schemas.feedback import FeedbackCreate
from app.services.feedback_service import record_feedback

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.post("")
async def submit(req: FeedbackCreate):
    record_feedback(
        message_id=req.message_id,
        rating=req.rating,
        question=req.question,
        answer=req.answer,
        comment=req.comment,
    )
    return {"status": "ok"}
