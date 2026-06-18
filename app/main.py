"""
Application entry point.

Run locally with:
    uvicorn app.main:app --reload

Then open http://127.0.0.1:8000/docs for interactive API documentation
(FastAPI generates this for you automatically from the schemas).
"""

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from . import crud, schemas
from .database import Base, engine, get_db
from .routers import analytics, orders

# Create database tables on startup if they don't exist.
# (For a real production app you'd use migrations — e.g. Alembic — instead.)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="WarungGo Analytics API",
    description="Order intake + real-time sales analytics for small restaurants.",
    version="0.1.0",
)


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "service": "warungo-analytics"}


@app.get("/menu", response_model=list[schemas.MenuItemRead], tags=["Menu"])
def get_menu(db: Session = Depends(get_db)):
    """The full menu."""
    return crud.list_menu(db)


app.include_router(orders.router)
app.include_router(analytics.router)
