from fastapi import APIRouter

from app.schemas.work_order import WorkOrderCreate, WorkOrderList, WorkOrderResponse
from app.services.work_order_service import create_work_order, get_work_order, list_work_orders

router = APIRouter(prefix="/work-order", tags=["work_order"])


@router.post("", response_model=WorkOrderResponse)
async def create(req: WorkOrderCreate):
    return create_work_order(
        question=req.question,
        patient_id=req.patient_id,
        category=req.category,
        ai_answer=req.ai_answer,
        ai_confidence=req.ai_confidence,
    )


@router.get("/{order_id}", response_model=WorkOrderResponse)
async def get(order_id: str):
    return get_work_order(order_id)


@router.get("", response_model=WorkOrderList)
async def list_all(status: str | None = None, limit: int = 20, offset: int = 0):
    items, total = list_work_orders(status=status, limit=limit, offset=offset)
    return WorkOrderList(items=items, total=total)
