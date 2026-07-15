import json
import logging
import random
from datetime import datetime
from pathlib import Path

from app.celery_app import app

logger = logging.getLogger(__name__)


@app.task
def run_daily_sampling() -> None:
    feedback_path = Path("/app/seed_data/feedback.json")
    analysis_path = Path("/app/seed_data/feedback_analysis.json")

    if not feedback_path.exists():
        logger.info("No feedback data to sample")
        return

    with open(feedback_path, encoding="utf-8") as f:
        feedback_data = json.load(f)

    if not feedback_data:
        return

    # sample up to 20 recent feedback items
    sample_size = min(20, len(feedback_data))
    samples = random.sample(feedback_data, sample_size)

    thumbs_up = sum(1 for s in samples if s["rating"] == "up")
    thumbs_down = sum(1 for s in samples if s["rating"] == "down")

    analysis = {
        "date": datetime.now().isoformat(),
        "total_feedback": len(feedback_data),
        "sample_size": sample_size,
        "thumbs_up": thumbs_up,
        "thumbs_down": thumbs_down,
        "satisfaction_rate": round(thumbs_up / sample_size, 2) if sample_size else 0,
        "samples": samples,
    }

    with open(analysis_path, "w", encoding="utf-8") as f:
        json.dump(analysis, f, ensure_ascii=False, indent=2)

    logger.info(
        f"Daily sampling done: {sample_size} items, "
        f"satisfaction={analysis['satisfaction_rate']:.0%}"
    )
