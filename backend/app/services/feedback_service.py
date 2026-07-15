import json
import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

_feedback_file = Path("/app/seed_data/feedback.json")


def record_feedback(
    message_id: str,
    rating: str,
    question: str = "",
    answer: str = "",
    comment: str = "",
) -> None:
    feedback_list = []
    if _feedback_file.exists():
        with open(_feedback_file, encoding="utf-8") as f:
            feedback_list = json.load(f)

    feedback_list.append({
        "message_id": message_id,
        "rating": rating,
        "question": question,
        "answer": answer,
        "comment": comment,
        "created_at": datetime.now().isoformat(),
    })

    with open(_feedback_file, "w", encoding="utf-8") as f:
        json.dump(feedback_list, f, ensure_ascii=False, indent=2)

    logger.info(f"Feedback recorded: msg={message_id}, rating={rating}")
