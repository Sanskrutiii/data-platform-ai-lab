import csv
import random
from pathlib import Path
from datetime import datetime, timedelta

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "datapulse" / "data" / "sample"

random.seed()

def read_csv(filename):
    with open(DATA_DIR / filename, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def append_csv(filename, rows):
    if not rows:
        return
    with open(DATA_DIR / filename, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writerows(rows)

customers = read_csv("customers.csv")
products = read_csv("products.csv")
orders_existing = read_csv("orders.csv")
items_existing = read_csv("order_items.csv")
payments_existing = read_csv("payments.csv")

next_order_id = max(int(r["order_id"]) for r in orders_existing) + 1
next_item_id = max(int(r["order_item_id"]) for r in items_existing) + 1
next_payment_id = max(int(r["payment_id"]) for r in payments_existing) + 1

customer_ids = [int(r["customer_id"]) for r in customers]
product_data = [
    {
        "product_id": int(r["product_id"]),
        "unit_price": float(r["unit_price"])
    }
    for r in products
]

latest_date = max(
    datetime.fromisoformat(r["order_date"])
    for r in orders_existing
)

statuses = [
    "COMPLETED", "COMPLETED", "COMPLETED",
    "PROCESSING", "PLACED", "CANCELLED", "REFUNDED"
]

payment_status_map = {
    "COMPLETED": "SUCCESS",
    "REFUNDED": "REFUNDED",
    "CANCELLED": "FAILED",
    "PROCESSING": "PENDING",
    "PLACED": "PENDING"
}

new_orders = []
new_items = []
new_payments = []

for order_id in range(next_order_id, next_order_id + 25):
    order_date = latest_date + timedelta(
        days=random.randint(1, 5),
        hours=random.randint(0, 23)
    )

    status = random.choice(statuses)
    new_orders.append({
        "order_id": order_id,
        "customer_id": random.choice(customer_ids),
        "order_date": order_date.isoformat(sep=" "),
        "order_status": status
    })

    selected_products = random.sample(
        product_data, random.randint(1, 4)
    )
    order_total = 0

    for product in selected_products:
        quantity = random.randint(1, 3)
        price = product["unit_price"]
        order_total += quantity * price

        new_items.append({
            "order_item_id": next_item_id,
            "order_id": order_id,
            "product_id": product["product_id"],
            "quantity": quantity,
            "unit_price": round(price, 2)
        })
        next_item_id += 1

    payment_status = payment_status_map[status]

    new_payments.append({
        "payment_id": next_payment_id,
        "order_id": order_id,
        "payment_date": (
            (order_date + timedelta(hours=1)).isoformat(sep=" ")
            if payment_status in ["SUCCESS", "REFUNDED"]
            else ""
        ),
        "amount": round(order_total, 2),
        "payment_status": payment_status
    })
    next_payment_id += 1

append_csv("orders.csv", new_orders)
append_csv("order_items.csv", new_items)
append_csv("payments.csv", new_payments)

print("Incremental data generated successfully!")
print(f"New orders: {len(new_orders)}")
print(f"New order items: {len(new_items)}")
print(f"New payments: {len(new_payments)}")
