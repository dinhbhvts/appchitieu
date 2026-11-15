"""Import every model here so SQLAlchemy's Base registry sees all tables.

Alembic and Base.metadata.create_all() only know about models that have been
imported at least once. Importing them in this package __init__ guarantees that
happens as soon as `app.models` is imported anywhere.
"""

from app.models.album_photo import AlbumPhoto
from app.models.asset import AssetSnapshot
from app.models.category import Category
from app.models.notebook_attachment import NotebookAttachment
from app.models.notebook_item import NotebookItem
from app.models.notebook_item_log import NotebookItemLog
from app.models.notebook_type import NotebookType
from app.models.push_subscription import PushSubscription
from app.models.savings import SavingsDeposit
from app.models.stock import (
    StockCashFlow,
    StockDividend,
    StockHolding,
    StockMonthSummary,
    StockTrade,
)
from app.models.transaction import Transaction
from app.models.user import User

__all__ = [
    "AlbumPhoto",
    "AssetSnapshot",
    "Category",
    "NotebookAttachment",
    "NotebookItem",
    "NotebookItemLog",
    "NotebookType",
    "PushSubscription",
    "SavingsDeposit",
    "StockCashFlow",
    "StockDividend",
    "StockHolding",
    "StockMonthSummary",
    "StockTrade",
    "Transaction",
    "User",
]
