"""Small, testable reference model for the Databricks notebook contract."""
from collections import defaultdict
from decimal import Decimal

VALID = {"PLACED", "SHIPPED", "CANCELLED"}

def latest_orders(rows):
    latest = {}
    for row in rows:
        if not row["order_id"] or row["status"] not in VALID:
            continue
        order_id = row["order_id"]
        position = (row["event_at"], int(row["event_seq"]), row["customer_id"])
        if order_id not in latest or position > latest[order_id][0]:
            latest[order_id] = (position, row)
    return {key: value[1] for key, value in latest.items()}

def customer_sales(rows):
    totals = defaultdict(lambda: {"count": 0, "sales": Decimal("0")})
    for order in latest_orders(rows).values():
        if order["status"] == "CANCELLED":
            continue
        customer = order["customer_id"]
        totals[customer]["count"] += 1
        totals[customer]["sales"] += Decimal(str(order["amount"]))
    return dict(totals)
