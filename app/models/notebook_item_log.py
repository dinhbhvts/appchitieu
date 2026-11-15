"""NotebookItemLog model - "Nhật ký" của 1 mục sổ tay.

Mỗi dòng là 1 lần thực hiện/1 mốc theo dòng thời gian: "15/11/2026 - Thay
lõi lọc". Dùng cho các loại có lịch sử lặp lại: child_milestone (Mốc của
con), maintenance (Bảo trì), periodic (Định kỳ), service (Dịch vụ) - danh
sách loại bật Nhật ký nằm ở frontend (NI_BUILTIN_FIELDS / _kNiFields), giống
cách các trường khác của NotebookItem. Thay cho việc ghi nối tiếp vào ô Ghi
chú: mỗi dòng sửa/xóa riêng được, sắp xếp + tìm kiếm chính xác.
"""

from datetime import date as date_type
from datetime import datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class NotebookItemLog(Base):
    __tablename__ = "notebook_item_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    notebook_item_id: Mapped[int] = mapped_column(
        ForeignKey("notebook_items.id"), nullable=False, index=True,
        comment="Mục sổ tay chứa dòng nhật ký này.",
    )
    log_date: Mapped[date_type] = mapped_column(
        Date, nullable=False,
        comment="Thời gian thực hiện (mặc định ngày nhập, người dùng sửa được).",
    )
    content: Mapped[str] = mapped_column(
        Text, nullable=False, comment="Nội dung thực hiện.",
    )

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
    updated_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)

    is_deleted: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False,
        comment="Xóa mềm: True = đã xóa từ UI, ẩn khỏi mọi danh sách.",
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
