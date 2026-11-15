"""Data-access layer for NotebookItemLog ("Nhật ký" của mục sổ tay)."""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.notebook_item_log import NotebookItemLog


def create(db: Session, data: dict) -> NotebookItemLog:
    row = NotebookItemLog(**data)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def get(db: Session, log_id: int) -> NotebookItemLog | None:
    row = db.get(NotebookItemLog, log_id)
    return None if row is None or row.is_deleted else row


def list_for_item(db: Session, item_id: int) -> list[NotebookItemLog]:
    """Mới nhất lên đầu: theo ngày giảm dần, cùng ngày thì dòng nhập sau trước."""
    stmt = (
        select(NotebookItemLog)
        .where(NotebookItemLog.notebook_item_id == item_id,
               NotebookItemLog.is_deleted.is_(False))
        .order_by(NotebookItemLog.log_date.desc(), NotebookItemLog.id.desc())
    )
    return list(db.scalars(stmt).all())


def list_for_items(db: Session, item_ids: list[int]) -> list[NotebookItemLog]:
    """Mọi dòng (chưa xóa) của nhiều mục, mới nhất trước - để tóm tắt 1 lần."""
    if not item_ids:
        return []
    stmt = (
        select(NotebookItemLog)
        .where(NotebookItemLog.notebook_item_id.in_(item_ids),
               NotebookItemLog.is_deleted.is_(False))
        .order_by(NotebookItemLog.log_date.desc(), NotebookItemLog.id.desc())
    )
    return list(db.scalars(stmt).all())


def update(db: Session, row: NotebookItemLog, changes: dict) -> NotebookItemLog:
    for field, value in changes.items():
        setattr(row, field, value)
    db.commit()
    db.refresh(row)
    return row


def delete(db: Session, row: NotebookItemLog) -> None:
    row.is_deleted = True
    row.deleted_at = datetime.utcnow()
    db.commit()
