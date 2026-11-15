"""notebook_item_logs table (Nhật ký của mục sổ tay)

Revision ID: c6f3a8e1d2b7
Revises: b5e2c7a9d4f1
Create Date: 2026-11-15 10:00:00.000000

Bảng mới notebook_item_logs - mỗi dòng 1 lần thực hiện/1 mốc theo thời gian
của 1 mục sổ tay (Mốc của con, Bảo trì, Định kỳ, Dịch vụ). Bảng mới nên app
cũng tự tạo lúc khởi động (create_all); migration này viết phòng thủ (bỏ qua
nếu bảng đã có) để chạy an toàn trong cả 2 trường hợp.
"""
from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = 'c6f3a8e1d2b7'
down_revision: str | None = 'b5e2c7a9d4f1'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    conn = op.get_bind()
    if sa.inspect(conn).has_table("notebook_item_logs"):
        return
    op.create_table(
        "notebook_item_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("notebook_item_id", sa.Integer(), sa.ForeignKey("notebook_items.id"),
                  nullable=False, comment="Mục sổ tay chứa dòng nhật ký này."),
        sa.Column("log_date", sa.Date(), nullable=False,
                  comment="Thời gian thực hiện (mặc định ngày nhập, người dùng sửa được)."),
        sa.Column("content", sa.Text(), nullable=False, comment="Nội dung thực hiện."),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("updated_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default=sa.false(),
                  comment="Xóa mềm: True = đã xóa từ UI, ẩn khỏi mọi danh sách."),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_notebook_item_logs_notebook_item_id", "notebook_item_logs",
                    ["notebook_item_id"])


def downgrade() -> None:
    conn = op.get_bind()
    if sa.inspect(conn).has_table("notebook_item_logs"):
        op.drop_index("ix_notebook_item_logs_notebook_item_id", table_name="notebook_item_logs")
        op.drop_table("notebook_item_logs")
