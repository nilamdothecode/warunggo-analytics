"""
Database tables, defined as Python classes (SQLAlchemy ORM models).

Three tables:
  - MenuItem  : a dish on the menu (name + price)
  - Order     : one customer order, with a timestamp and a status
  - OrderItem : a single line inside an order (e.g. "2x Nasi Goreng")

We snapshot the name and price onto OrderItem at the time of ordering.
That way, if the menu price changes next month, old sales reports stay
accurate. (A common real-world gotcha — worth doing from day one.)
"""

from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def _now() -> datetime:
    """Current UTC time. Wrapped so we use a timezone-aware value."""
    return datetime.now(timezone.utc)


class MenuItem(Base):
    __tablename__ = "menu_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    category: Mapped[str] = mapped_column(String, default="Main")


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    customer_name: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String, default="received")  # received | preparing | done
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now, index=True)

    # One order has many items. `cascade` means deleting an order also
    # deletes its line items.
    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order", cascade="all, delete-orphan"
    )

    @property
    def total(self) -> float:
        """Order total, computed from its line items."""
        return round(sum(item.line_total for item in self.items), 2)


class OrderItem(Base):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), nullable=False)
    menu_item_id: Mapped[int] = mapped_column(ForeignKey("menu_items.id"), nullable=False)

    # Snapshots taken at order time (see module docstring).
    name: Mapped[str] = mapped_column(String, nullable=False)
    unit_price: Mapped[float] = mapped_column(Float, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, default=1)

    order: Mapped["Order"] = relationship(back_populates="items")

    @property
    def line_total(self) -> float:
        return round(self.unit_price * self.quantity, 2)
