# WarungGo Analytics API

A backend service that handles order intake and turns it into **real-time sales analytics** for small restaurants — best-selling dishes, busiest hours, and daily revenue, all from a clean REST API.

Built with **FastAPI**, **SQLAlchemy**, and **Pydantic**. Runs on SQLite out of the box with zero setup, and swaps to PostgreSQL by changing one line.

> Companion backend to [WarungGo](#) — the customer ordering app and live kitchen dashboard. This service is the analytics brain behind it.

---

## Why this exists

The original WarungGo solved the chaos of taking orders. The natural next question from any restaurant owner is: *"So what's actually selling, and when?"* This API answers that — every order is stored, and a few endpoints turn that history into the numbers that drive stock and staffing decisions.

## Features

- **Order intake** — place orders, list them, update status (`received → preparing → done`)
- **Price snapshots** — line items record the price *at order time*, so old reports stay accurate when the menu changes
- **Analytics endpoints**
  - Daily sales summary (revenue, order count, average order value)
  - Sales summary for any date range
  - Top-selling menu items
  - Busiest hours of the day
- **Auto-generated interactive docs** at `/docs`
- **Tested** with `pytest` against an isolated in-memory database

## Tech stack

| Layer      | Choice                          |
|------------|---------------------------------|
| Framework  | FastAPI                         |
| ORM        | SQLAlchemy 2.0                  |
| Validation | Pydantic v2                     |
| Database   | SQLite (default) / PostgreSQL   |
| Tests      | pytest + FastAPI TestClient     |

## Getting started

```bash
# 1. (Recommended) create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Seed sample data (a menu + a week of realistic orders)
python -m app.seed

# 4. Run the server
uvicorn app.main:app --reload
```

Then open **http://127.0.0.1:8000/docs** — you can try every endpoint right from the browser.

## Example requests

```bash
# Place an order
curl -X POST http://127.0.0.1:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"customer_name": "Aiman", "items": [{"menu_item_id": 1, "quantity": 2}]}'

# Today's sales
curl http://127.0.0.1:8000/analytics/daily-sales

# Top 5 best-sellers
curl http://127.0.0.1:8000/analytics/top-items?limit=5

# Busiest hours
curl http://127.0.0.1:8000/analytics/busiest-hours
```

## Running the tests

```bash
pytest
```

## Project structure

```
warungo-analytics/
├── app/
│   ├── main.py          # app entry point + router wiring
│   ├── database.py      # engine, session, get_db dependency
│   ├── models.py        # SQLAlchemy tables
│   ├── schemas.py       # Pydantic request/response shapes
│   ├── crud.py          # all database operations
│   ├── seed.py          # sample data generator
│   └── routers/
│       ├── orders.py    # /orders endpoints
│       └── analytics.py # /analytics endpoints
├── tests/
│   └── test_orders.py
├── requirements.txt
├── .env.example
└── README.md
```

## Switching to PostgreSQL

1. Uncomment `psycopg` in `requirements.txt` and reinstall.
2. Copy `.env.example` to `.env` and set `DATABASE_URL` to your Postgres connection string.

No code changes needed — SQLAlchemy handles the rest.

## Roadmap ideas

- Authentication for kitchen vs. owner roles
- WebSocket push so a dashboard updates the moment an order lands
- Weekly summary emailed automatically
- A small chart frontend on top of the analytics endpoints

---

Built as a portfolio project. Feedback welcome.
