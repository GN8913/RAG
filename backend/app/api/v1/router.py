from fastapi import APIRouter

from app.api.v1 import admin, chat, feedback, work_order

router = APIRouter(prefix="/api/v1")
router.include_router(chat.router)
router.include_router(work_order.router)
router.include_router(feedback.router)
router.include_router(admin.router)
