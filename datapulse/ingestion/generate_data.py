
import csv
import random
from pathlib import Path
from datetime import datetime, timedelta

random.seed(42)

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "datapulse" / "data" / "sample"
OUTPUT.mkdir(parents=True, exist_ok=True)

def save_csv(filename, rows):
    if not rows:
        return

    with open(OUTPUT / filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

# 1. Customers
cities = ["Mumbai", "Pune", "Delhi", "Bengaluru", "Hyderabad"]
segments = ["REGULAR", "PREMIUM", "VIP"]

customers = [
    {
        "customer_id": i,
        "customer_name": f"Customer_{i}",
        "email": f"customer{i}@example.com",
        "city": random.choice(cities),
        "customer_segment": random.choice(segments),
    }
    for i in range(1, 101)
]

# 2. Products
categories = ["Electronics", "Fashion", "Grocery", "Home", "Beauty"]

products = [
    {
        "product_id": i,
        "product_name": f"Product_{i}",
        "category": random.choice(categories),
        "unit_price": round(random.uniform(100, 15000), 2),
    }
    for i in range(1, 31)
]

# 3. Orders and order items
orders = []
order_items = []
payments = []

statuses = ["COMPLETED", "COMPLETED", "COMPLETED",
            "PROCESSING", "PLACED", "CANCELLED", "REFUNDED"]

start_date = datetime(2026, 1, 1)

for order_id in range(1, 501):
    order_date = start_date + timedelta(
        days=random.randint(0, 350),
        hours=random.randint(0, 23),
    )

    status = random.choice(statuses)
    customer_id = random.randint(1, 100)

    orders.append({
        "order_id": order_id,
        "customer_id": customer_id,
        "order_date": order_date.isoformat(sep=" "),
        "order_status": status,
    })

    # One to four distinct products per order
    selected_products = random.sample(products, random.randint(1, 4))
    order_total = 0

    for product in selected_products:
        quantity = random.randint(1, 3)
        unit_price = product["unit_price"]
        order_total += quantity * unit_price

        order_items.append({
            "order_item_id": len(order_items) + 1,
            "order_id": order_id,
            "product_id": product["product_id"],
            "quantity": quantity,
            "unit_price": unit_price,
        })

    payment_status = {
        "COMPLETED": "SUCCESS",
        "REFUNDED": "REFUNDED",
        "CANCELLED": "FAILED",
        "PROCESSING": "PENDING",
        "PLACED": "PENDING",
    }[status]

    payments.append({
        "payment_id": order_id,
        "order_id": order_id,
        "payment_date": (
            (order_date + timedelta(hours=1)).isoformat(sep=" ")
            if payment_status in ["SUCCESS", "REFUNDED"]
            else ""
        ),
        "amount": round(order_total, 2),
        "payment_status": payment_status,
    })

# 4. Save all datasets
save_csv("customers.csv", customers)
save_csv("products.csv", products)
save_csv("orders.csv", orders)
save_csv("order_items.csv", order_items)
save_csv("payments.csv", payments)

print("NovaMart synthetic data generated successfully!")
print(f"Output folder: {OUTPUT}")
print(f"Customers: {len(customers)}")
print(f"Products: {len(products)}")
print(f"Orders: {len(orders)}")
print(f"Order items: {len(order_items)}")
print(f"Payments: {len(payments)}")
