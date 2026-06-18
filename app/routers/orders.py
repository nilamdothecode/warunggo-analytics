"""
Order endpoints. Mounted under /orders by main.py.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..database import get_db

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("", response_model=schemas.OrderRead, status_code=201)
def create_order(payload: schemas.OrderCreate, db: Session = Depends(get_db)):
    """Place a new order."""
    try:
        return crud.create_order(db, payload)
    except ValueError as e:
        # e.g. a menu item id that doesn't exist
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=list[schemas.OrderRead])
def list_orders(limit: int = 50, db: Session = Depends(get_db)):
    """List the most recent orders."""
    return crud.list_orders(db, limit=limit)


@router.get("/{order_id}", response_model=schemas.OrderRead)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = crud.get_order(db, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.patch("/{order_id}/status", response_model=schemas.OrderRead)
def update_status(order_id: int, payload: schemas.OrderStatusUpdate, db: Session = Depends(get_db)):
    """Update an order's status (received → preparing → done)."""
    allowed = {"received", "preparing", "done"}
    if payload.status not in allowed:
        raise HTTPException(status_code=400, detail=f"status must be one of {allowed}")

    order = crud.update_status(db, order_id, payload.status)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order
