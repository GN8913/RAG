import logging

from app.celery_app import app
from app.config import settings
from app.services.vector_store import get_client

logger = logging.getLogger(__name__)


@app.task
def check_index_health() -> None:
    client = get_client()
    info = client.get_collection(settings.qdrant_collection)
    logger.info(
        f"Index health: vectors={info.vectors_count}, points={info.points_count}"
    )
    if info.points_count == 0:
        logger.warning("Qdrant collection is empty!")
    return {
        "vectors_count": info.vectors_count,
        "points_count": info.points_count,
    }
