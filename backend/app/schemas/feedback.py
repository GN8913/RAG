from pydantic import BaseModel


class FeedbackCreate(BaseModel):
    message_id: str
    rating: str  # "up" or "down"
    question: str = ""
    answer: str = ""
    comment: str = ""
