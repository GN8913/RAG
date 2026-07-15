import json
import logging
import uuid
from datetime import datetime
from pathlib import Path

from app.schemas.work_order import WorkOrderResponse

logger = logging.getLogger(__name__)

_work_orders: dict[str, dict] = {}
_orders_file = Path("/app/seed_data/work_orders.json")


def _load() -> None:
    if _orders_file.exists():
        with open(_orders_file, encoding="utf-8") as f:
            data = json.load(f)
            for item in data:
                _work_orders[item["id"]] = item


def _save() -> None:
    with open(_orders_file, "w", encoding="utf-8") as f:
        json.dump(list(_work_orders.values()), f, ensure_ascii=False, indent=2)


def create_work_order(
    question: str,
    patient_id: str | None = None,
    category: str = "一般咨询",
    ai_answer: str = "",
    ai_confidence: float = 0.0,
) -> WorkOrderResponse:
    order_id = str(uuid.uuid4())[:8]
    order = {
        "id": order_id,
        "patient_id": patient_id,
        "patient_name": "",
        "category": category,
        "question": question,
        "ai_answer": ai_answer,
        "ai_confidence": ai_confidence,
        "reply_draft": ai_answer[:200] if ai_answer else "",
        "urgency": "低",
        "status": "待处理",
        "created_at": datetime.now().isoformat(),
        "assigned_to": None,
    }
    _work_orders[order_id] = order
    _save()
    logger.info(f"Work order created: {order_id}, category={category}")
    return WorkOrderResponse(**order)


def get_work_order(order_id: str) -> WorkOrderResponse:
    _load()
    if order_id not in _work_orders:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="工单不存在")
    return WorkOrderResponse(**_work_orders[order_id])


def list_work_orders(status: str | None = None, limit: int = 20, offset: int = 0) -> tuple[list[WorkOrderResponse], int]:
    _load()
    items = list(_work_orders.values())
    if status:
        items = [o for o in items if o["status"] == status]
    items.sort(key=lambda x: x["created_at"], reverse=True)
    total = len(items)
    page = items[offset : offset + limit]
    return [WorkOrderResponse(**o) for o in page], total
