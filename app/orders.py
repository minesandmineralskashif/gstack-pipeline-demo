"""Synthetic PulseBilling order pagination module.

Demonstrates the exact class of off-by-one pagination and input validation bugs
caught by garrytan/gstack's /review workflow even when naive tests pass.
"""
from dataclasses import dataclass
from typing import Dict, List, Any

PAGE_SIZE = 20


@dataclass(frozen=True)
class Order:
    order_id: str
    customer_id: str
    amount_cents: int
    created_at: int
    status: str = "paid"


def generate_synthetic_orders() -> List[Order]:
    """Return 100% synthetic orders for two fictional customers."""
    orders: List[Order] = []
    # Customer 'cust_northwind' has 5 recent orders (the exact edge case where page 1 broke)
    for i in range(1, 6):
        orders.append(Order(
            order_id=f"ORD-NW-100{i}",
            customer_id="cust_northwind",
            amount_cents=2500 * i,
            created_at=1766700000 + i * 3600,
            status="paid",
        ))
    # Customer 'cust_aurora' has 25 orders spanning 2 pages
    for i in range(1, 26):
        orders.append(Order(
            order_id=f"ORD-AU-20{i:02d}",
            customer_id="cust_aurora",
            amount_cents=1900 + (i * 150),
            created_at=1766600000 + i * 1800,
            status="paid" if i % 4 != 0 else "refunded",
        ))
    return orders


def list_orders_buggy(orders: List[Order], customer_id: str, page: Any = 1) -> Dict[str, Any]:
    """BUGGY implementation before gstack /review:
    1. Off-by-one: uses page * PAGE_SIZE, skipping the 20 newest orders on page 1.
    2. No validation: non-numeric or <= 0 page silently returns empty list instead of 400.
    """
    try:
        p = int(page)
    except (TypeError, ValueError):
        return {"status": 200, "orders": [], "page": page, "pages": 0}
    mine = sorted(
        [o for o in orders if o.customer_id == customer_id],
        key=lambda o: o.created_at,
        reverse=True,
    )
    start = p * PAGE_SIZE  # BUG: skips first 20 orders when page=1
    pages = (len(mine) + PAGE_SIZE - 1) // PAGE_SIZE
    return {
        "status": 200,
        "orders": [o.__dict__ for o in mine[start:start + PAGE_SIZE]],
        "page": p,
        "pages": pages,
        "total": len(mine),
    }


def list_orders_fixed(orders: List[Order], customer_id: str, page: Any = 1) -> Dict[str, Any]:
    """FIXED implementation after gstack /review:
    1. Validates page is a positive integer >= 1 (otherwise returns 400 Bad Request).
    2. Uses 1-based offset (page - 1) * PAGE_SIZE so page 1 returns the newest 20 orders.
    """
    if isinstance(page, bool):
        return {"status": 400, "error": "Invalid page parameter: must be a positive integer >= 1"}
    try:
        p = int(page)
    except (TypeError, ValueError):
        return {"status": 400, "error": f"Invalid page parameter '{page}': must be a positive integer >= 1"}
    if p < 1:
        return {"status": 400, "error": f"Invalid page parameter '{p}': must be >= 1"}

    mine = sorted(
        [o for o in orders if o.customer_id == customer_id],
        key=lambda o: o.created_at,
        reverse=True,
    )
    start = (p - 1) * PAGE_SIZE
    pages = (len(mine) + PAGE_SIZE - 1) // PAGE_SIZE
    return {
        "status": 200,
        "orders": [o.__dict__ for o in mine[start:start + PAGE_SIZE]],
        "page": p,
        "pages": pages,
        "total": len(mine),
    }
