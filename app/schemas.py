"""
Pydantic schemas — the shapes of data going IN and OUT of the API.

This is the part of FastAPI that feels different from Node. You declare
what a request body must look like, and FastAPI validates it for you and
auto-generates interactive API docs. No manual checking required.

Naming convention used here:
  - ...Create  : what the client must SEND to create something
  - ...Read    : what the API SENDS BACK
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# ---------- Menu ----------
class MenuItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # let it read from ORM objects

    id: int
    name: str
    price: float
    category: str


# ---------- Order line items ----------
class OrderItemCreate(BaseModel):
    menu_item_id: int
    quantity: int = Field(default=1, ge=1)  # ge=1 → must be at least 1


class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    unit_price: float
    quantity: int
    line_total: float


# ---------- Orders ----------
class OrderCreate(BaseModel):
    customer_name: str = Field(min_length=1)
    items: list[OrderItemCreate] = Field(min_length=1)  # an order needs >=1 item


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_name: str
    status: str
    created_at: datetime
    total: float
    items: list[OrderItemRead]


class OrderStatusUpdate(BaseModel):
    status: str  # received | preparing | done


# ---------- Analytics responses ----------
class SalesSummary(BaseModel):
    period_start: datetime
    period_end: datetime
    order_count: int
    total_revenue: float
    average_order_value: float


class TopItem(BaseModel):
    name: str
    quantity_sold: int
    revenue: float


class HourlyCount(BaseModel):
    hour: int  # 0–23
    order_count: int
