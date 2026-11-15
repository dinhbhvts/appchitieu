"""Business logic for "Nhật ký" (NotebookItemLog) của mục sổ tay."""

from sqlalchemy.orm import Session

from app.repositories import notebook_item_log_repository as repo
from app.repositories import notebook_item_repository as item_repo
from app.schemas.notebook_item import NotebookItemLogCreate, NotebookItemLogUpdate

MAX_CONTENT_LEN = 2000


def _clean_content(content: str | None) -> str:
    text = (content or "").strip()
    if not text:
        raise ValueError("Nhập nội dung nhật ký")
    if len(text) > MAX_CONTENT_LEN:
        raise ValueError(f"Nội dung tối đa {MAX_CONTENT_LEN} ký tự")
    return text


def _get_item(db: Session, item_id: int):
    item = item_repo.get(db, item_id)
    if item is None or item.is_deleted:
        raise LookupError("Không tìm thấy mục sổ tay")
    return item


def list_logs(db: Session, item_id: int):
    _get_item(db, item_id)
    return repo.list_for_item(db, item_id)


def add_log(db: Session, item_id: int, payload: NotebookItemLogCreate, actor_id=None):
    _get_item(db, item_id)
    return repo.create(db, {
        "notebook_item_id": item_id,
        "log_date": payload.log_date,
        "content": _clean_content(payload.content),
        "updated_by": actor_id,
    })


def update_log(db: Session, log_id: int, payload: NotebookItemLogUpdate, actor_id=None):
    row = repo.get(db, log_id)
    if row is None:
        return None
    changes = payload.model_dump(exclude_unset=True)
    if "content" in changes:
        changes["content"] = _clean_content(changes["content"])
    if changes.get("log_date", True) is None:
        changes.pop("log_date")
    changes["updated_by"] = actor_id
    return repo.update(db, row, changes)


def delete_log(db: Session, log_id: int) -> bool:
    row = repo.get(db, log_id)
    if row is None:
        return False
    repo.delete(db, row)
    return True


def attach_summaries(db: Session, items: list) -> list:
    """Gắn log_count / last_log_date / last_log_content vào từng mục (thuộc
    tính tạm, không lưu DB) để danh sách hiện "Gần nhất: ..." mà không phải
    gọi API riêng cho từng mục."""
    logs = repo.list_for_items(db, [i.id for i in items])
    by_item: dict[int, list] = {}
    for log in logs:
        by_item.setdefault(log.notebook_item_id, []).append(log)
    for item in items:
        rows = by_item.get(item.id, [])
        item.log_count = len(rows)
        item.last_log_date = rows[0].log_date if rows else None
        item.last_log_content = rows[0].content if rows else None
    return items
