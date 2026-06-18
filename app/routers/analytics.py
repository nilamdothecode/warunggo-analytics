"""
Analytics endpoints — the part that turns raw orders into insight.
This is what makes the project more than a CRUD app. Mounted under /analytics.
"""

from datetime import date, datetime, time, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..database import get_db

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/daily-sales", response_model=schemas.SalesSummary)
def daily_sales(
    day: date = Query(default_factory=date.today, description="Date in YYYY-MM-DD"),
    db: Session = Depends(get_db),
):
    """Sales summary for a single day."""
    start = datetime.combine(day, time.min)
    end = start + timedelta(days=1)
    return crud.sales_summary(db, start, end)


@router.get("/sales-summary", response_model=schemas.SalesSummary)
def sales_summary(
    start: datetime = Query(..., description="Start of range (inclusive)"),
    end: datetime = Query(..., description="End of range (exclusive)"),
    db: Session = Depends(get_db),
):
    """Sales summary for an arbitrary date/time range."""
    return crud.sales_summary(db, start, end)


@router.get("/top-items", response_model=list[schemas.TopItem])
def top_items(limit: int = 5, db: Session = Depends(get_db)):
    """Best-selling menu items by quantity."""
    return crud.top_items(db, limit=limit)


@router.get("/busiest-hours", response_model=list[schemas.HourlyCount])
def busiest_hours(db: Session = Depends(get_db)):
    """Order count grouped by hour of day — find your rush hours."""
    return crud.orders_by_hour(db)
