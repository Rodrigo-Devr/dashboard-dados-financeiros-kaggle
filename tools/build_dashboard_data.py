import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset"
OUTPUT = ROOT / "design-system" / "assets" / "dashboard-data.js"


def read_csv(name):
    with (DATASET / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def number(value):
    if value == "":
        return None
    value = float(value)
    return int(value) if value.is_integer() else value


orders = read_csv("orders.csv")
customers = read_csv("customers.csv")
products = read_csv("product_summary.csv")

customer_by_id = {row["customer_id"]: row for row in customers}

compact_orders = []
for row in orders:
    customer = customer_by_id[row["customer_id"]]
    compact_orders.append(
        {
            "id": row["order_id"],
            "customer": row["customer_id"],
            "date": row["order_date"],
            "year": int(row["year"]),
            "month": int(row["month"]),
            "category": row["category"],
            "revenue": number(row["total_amount_usd"]),
            "quantity": int(row["quantity"]),
            "device": row["device_used"],
            "status": row["order_status"],
            "returned": row["returned"] == "1",
            "repeat": row["is_repeat_customer"] == "1",
            "rating": number(row["customer_rating"]),
            "country": customer["country"],
        }
    )

compact_products = [
    {
        "category": row["category"],
        "product": row["product_name"],
        "orders": int(row["total_orders"]),
        "revenue": number(row["total_revenue_usd"]),
        "rating": number(row["avg_rating"]),
        "returns": number(row["return_rate"]),
        "discount": number(row["avg_discount_pct"]),
        "delivery": number(row["avg_delivery_days"]),
    }
    for row in products
]

payload = {
    "orders": compact_orders,
    "products": compact_products,
    "meta": {
        "generatedFrom": [
            "orders.csv",
            "customers.csv",
            "product_summary.csv",
            "monthly_revenue.csv",
        ],
        "periodStart": min(row["date"] for row in compact_orders),
        "periodEnd": max(row["date"] for row in compact_orders),
    },
}

OUTPUT.write_text(
    "window.DASHBOARD_DATA=" + json.dumps(payload, separators=(",", ":")) + ";\n",
    encoding="utf-8",
)
print(f"Wrote {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")
