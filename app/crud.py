"""
The CRUD layer — all database reads/writes live here, kept separate from
the routes. Routes handle HTTP; this file handles data. Keeping them apart
makes the code easier to test and to reason about as it grows.
"""

# Lets the modern "X | None" type-hint syntax work on Python 3.9 too,
# by treating all annotations as text instead of evaluating them at runtime.

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import models, schemas


# ---------- Orders ----------
def create_order(db: Session, payload: schemas.OrderCreate) -> models.Order:
    order = models.Order(customer_name=payload.customer_name)

    for line in payload.items:
        menu_item = db.get(models.MenuItem, line.menu_item_id)
        if menu_item is None:
            raise ValueError(f"Menu item {line.menu_item_id} does not exist")

        order.items.append(
            models.OrderItem(
                menu_item_id=menu_item.id,
                name=menu_item.name,         # snapshot
                unit_price=menu_item.price,  # snapshot
                quantity=line.quantity,
            )
        )

    db.add(order)
    db.commit()
    db.refresh(order)
    return order


def get_order(db: Session, order_id: int) -> models.Order | None:
    return db.get(models.Order, order_id)


def list_orders(db: Session, limit: int = 50) -> list[models.Order]:
    stmt = select(models.Order).order_by(models.Order.created_at.desc()).limit(limit)
    return list(db.scalars(stmt))


def update_status(db: Session, order_id: int, status: str) -> models.Order | None:
    order = db.get(models.Order, order_id)
    if order is None:
        return None
    order.status = status
    db.commit()
    db.refresh(order)
    return order


# ---------- Menu ----------
def list_menu(db: Session) -> list[models.MenuItem]:
    return list(db.scalars(select(models.MenuItem)))


# ---------- Analytics ----------
def sales_summary(db: Session, start: datetime, end: datetime) -> schemas.SalesSummary:
    """Total orders + revenue between two timestamps."""
    orders = list(
        db.scalars(
            select(models.Order).where(
                models.Order.created_at >= start,
                models.Order.created_at < end,
            )
        )
    )
    total = round(sum(o.total for o in orders), 2)
    count = len(orders)
    avg = round(total / count, 2) if count else 0.0

    return schemas.SalesSummary(
        period_start=start,
        period_end=end,
        order_count=count,
        total_revenue=total,
        average_order_value=avg,
    )


def top_items(db: Session, limit: int = 5) -> list[schemas.TopItem]:
    """Best-selling menu items by quantity sold."""
    stmt = (
        select(
            models.OrderItem.name,
            func.sum(models.OrderItem.quantity).label("qty"),
            func.sum(models.OrderItem.quantity * models.OrderItem.unit_price).label("rev"),
        )
        .group_by(models.OrderItem.name)
        .order_by(func.sum(models.OrderItem.quantity).desc())
        .limit(limit)
    )
    return [
        schemas.TopItem(name=row.name, quantity_sold=int(row.qty), revenue=round(row.rev, 2))
        for row in db.execute(stmt)
    ]


def orders_by_hour(db: Session) -> list[schemas.HourlyCount]:
    """
    How many orders land in each hour of the day (0–23).

    We do the grouping in Python rather than SQL here, because the exact
    SQL for "extract the hour from a timestamp" differs between SQLite and
    PostgreSQL. Doing it in Python keeps this code database-agnostic — a
    fine trade-off at this scale.
    """
    buckets = {h: 0 for h in range(24)}
    for order in db.scalars(select(models.Order)):
        buckets[order.created_at.hour] += 1
    return [schemas.HourlyCount(hour=h, order_count=c) for h, c in buckets.items()]
