"""
Seed the database with a sample menu and a few days of realistic orders,
so the analytics endpoints return something meaningful right away.

Run once with:
    python -m app.seed
"""

import random
from datetime import datetime, timedelta, timezone

from .database import Base, SessionLocal, engine
from .models import MenuItem, Order, OrderItem

MENU = [
    ("Nasi Goreng Kampung", 8.50, "Main"),
    ("Mee Goreng Mamak", 7.00, "Main"),
    ("Roti Canai", 1.50, "Main"),
    ("Ayam Goreng Berempah", 9.50, "Main"),
    ("Teh Tarik", 2.50, "Drink"),
    ("Kopi O", 2.00, "Drink"),
    ("Milo Ais", 3.50, "Drink"),
    ("Cendol", 4.50, "Dessert"),
]

CUSTOMERS = ["Aiman", "Siti", "Raj", "Mei Ling", "Faiz", "Nurul", "Kumar", "Wei Jie"]

# Lunch and dinner are busier — weight the hours so the analytics look real.
HOUR_WEIGHTS = {12: 8, 13: 9, 14: 5, 18: 6, 19: 8, 20: 7, 21: 4}


def run():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Start clean so re-running doesn't pile up duplicates.
    db.query(OrderItem).delete()
    db.query(Order).delete()
    db.query(MenuItem).delete()
    db.commit()

    menu_items = [MenuItem(name=n, price=p, category=c) for n, p, c in MENU]
    db.add_all(menu_items)
    db.commit()

    hours = list(HOUR_WEIGHTS.keys())
    weights = list(HOUR_WEIGHTS.values())

    order_count = 0
    # Generate orders across the last 7 days.
    for days_ago in range(7):
        day = datetime.now(timezone.utc) - timedelta(days=days_ago)
        for _ in range(random.randint(10, 20)):
            hour = random.choices(hours, weights=weights)[0]
            created = day.replace(
                hour=hour, minute=random.randint(0, 59), second=random.randint(0, 59)
            )
            order = Order(
                customer_name=random.choice(CUSTOMERS),
                status="done",
                created_at=created,
            )
            for item in random.sample(menu_items, k=random.randint(1, 3)):
                order.items.append(
                    OrderItem(
                        menu_item_id=item.id,
                        name=item.name,
                        unit_price=item.price,
                        quantity=random.randint(1, 3),
                    )
                )
            db.add(order)
            order_count += 1

    db.commit()
    db.close()
    print(f"Seeded {len(MENU)} menu items and {order_count} orders across 7 days.")


if __name__ == "__main__":
    run()
