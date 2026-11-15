"""HTTP endpoints cho "Nhật ký" của mục sổ tay (NotebookItemLog)."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.common import Message
from app.schemas.notebook_item import (
    NotebookItemLogCreate,
    NotebookItemLogRead,
    NotebookItemLogUpdate,
)
from app.services import notebook_item_log_service as service

router = APIRouter(tags=["notebook-item-logs"])


@router.get("/notebook-items/{item_id}/logs", response_model=list[NotebookItemLogRead])
def list_logs(item_id: int, db: Session = Depends(get_db)):
    """Nhật ký của 1 mục, mới nhất lên đầu."""
    try:
        return service.list_logs(db, item_id)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/notebook-items/{item_id}/logs", response_model=NotebookItemLogRead,
             status_code=201)
def add_log(
    item_id: int, payload: NotebookItemLogCreate, db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    try:
        return service.add_log(db, item_id, payload, actor_id=current.id)
    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/notebook-logs/{log_id}", response_model=NotebookItemLogRead)
def update_log(
    log_id: int, payload: NotebookItemLogUpdate, db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    try:
        row = service.update_log(db, log_id, payload, actor_id=current.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if row is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy dòng nhật ký")
    return row


@router.delete("/notebook-logs/{log_id}", response_model=Message)
def delete_log(log_id: int, db: Session = Depends(get_db)):
    if not service.delete_log(db, log_id):
        raise HTTPException(status_code=404, detail="Không tìm thấy dòng nhật ký")
    return Message(detail="Đã xóa dòng nhật ký")
