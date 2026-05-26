"""
ShopSphere Tool Definitions
"""

from langchain_core.tools import tool
from typing import Optional
from datetime import datetime, timedelta

MOCK_PRODUCTS = {
    "SHOE-001": {"name": "Nike Air Force 1", "category": "shoes", "price": 120.00, "description": "Classic sneaker", "in_stock": True},
    "SHOE-002": {"name": "Adidas Ultra Boost", "category": "shoes", "price": 180.00, "description": "Performance running shoe", "in_stock": True},
    "TSHIRT-001": {"name": "Cotton T-Shirt", "category": "apparel", "price": 29.99, "description": "100 cotton comfort", "in_stock": True},
    "JACKET-001": {"name": "Winter Jacket", "category": "outerwear", "price": 199.99, "description": "Waterproof winter jacket", "in_stock": False},
}

MOCK_ORDERS = {
    "CC-4821": {"customer_email": "john@example.com", "items": ["SHOE-001", "TSHIRT-001"], "total": 149.99, "status": "shipped", "created_at": (datetime.now() - timedelta(days=5)).isoformat(), "tracking": "1Z999AA10123456784"},
    "CC-4822": {"customer_email": "jane@example.com", "items": ["SHOE-002"], "total": 180.00, "status": "processing", "created_at": (datetime.now() - timedelta(days=1)).isoformat(), "tracking": None},
}

MOCK_COUPONS = {
    "SUMMER20": {"discount_percent": 20, "valid": True},
    "NEWUSER10": {"discount_percent": 10, "valid": True},
    "EXPIRED05": {"discount_percent": 5, "valid": False},
}

STORE_HOURS = {
    "new_york": {"open": "09:00", "close": "21:00", "timezone": "EST"},
    "los_angeles": {"open": "10:00", "close": "20:00", "timezone": "PST"},
    "chicago": {"open": "09:00", "close": "20:00", "timezone": "CST"},
}


@tool
def search_products(query: str = "", category: Optional[str] = None, max_price: Optional[float] = None) -> dict:
    """Search the product catalog by keyword, optional category filter, and max price."""
    results = []
    for sku, p in MOCK_PRODUCTS.items():
        q = query.lower()
        if q and q not in p["name"].lower() and q not in p["description"].lower():
            continue
        if category and p["category"] != category:
            continue
        if max_price and p["price"] > max_price:
            continue
        results.append({"sku": sku, "name": p["name"], "price": p["price"], "in_stock": p["in_stock"]})

    return {"results": results, "count": len(results)}


@tool
def get_order_status(order_id: str, customer_email: str) -> dict:
    """Look up order status by order_id and customer_email for verification."""
    if order_id not in MOCK_ORDERS:
        return {"error": "Order not found"}

    order = MOCK_ORDERS[order_id]
    if order["customer_email"].lower() != customer_email.lower():
        return {"error": "Email does not match order"}

    return {
        "order_id": order_id,
        "status": order["status"],
        "items": order["items"],
        "total": order["total"],
        "tracking": order.get("tracking"),
    }


@tool
def apply_coupon(code: str, cart_total: float) -> dict:
    """Apply a coupon code to a cart total and return the discounted price."""
    if code not in MOCK_COUPONS:
        return {"valid": False, "error": "Coupon not found", "new_total": cart_total}

    coupon = MOCK_COUPONS[code]
    if not coupon["valid"]:
        return {"valid": False, "error": "Coupon expired", "new_total": cart_total}

    discount = round(cart_total * coupon["discount_percent"] / 100, 2)
    return {"valid": True, "discount_percent": coupon["discount_percent"], "discount": discount, "new_total": round(cart_total - discount, 2)}


@tool
def get_store_hours(location: str) -> dict:
    """Get opening hours for a store location (new_york, los_angeles, chicago)."""
    key = location.lower().replace(" ", "_")
    if key not in STORE_HOURS:
        return {"error": f"Unknown location. Available: {', '.join(STORE_HOURS)}"}

    h = STORE_HOURS[key]
    return {"location": key, "open": h["open"], "close": h["close"], "timezone": h["timezone"]}
