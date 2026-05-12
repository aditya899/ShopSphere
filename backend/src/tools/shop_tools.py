"""
ShopSphere Tool Definitions
Part A - Tool Definitions & Basic Agent
"""

from langchain_core.tools import tool
from typing import Optional
import json
from datetime import datetime, timedelta

# Mock database for products
MOCK_PRODUCTS = {
    "SHOE-001": {
        "name": "Nike Air Force 1",
        "category": "shoes",
        "price": 120.00,
        "description": "Classic sneaker",
        "in_stock": True,
    },
    "SHOE-002": {
        "name": "Adidas Ultra Boost",
        "category": "shoes",
        "price": 180.00,
        "description": "Performance running shoe",
        "in_stock": True,
    },
    "TSHIRT-001": {
        "name": "Cotton T-Shirt",
        "category": "apparel",
        "price": 29.99,
        "description": "100 cotton comfort",
        "in_stock": True,
    },
    "JACKET-001": {
        "name": "Winter Jacket",
        "category": "outerwear",
        "price": 199.99,
        "description": "Waterproof winter jacket",
        "in_stock": False,
    },
}

# Mock order database
MOCK_ORDERS = {
    "CC-4821": {
        "customer_email": "john@example.com",
        "items": ["SHOE-001", "TSHIRT-001"],
        "total": 149.99,
        "status": "shipped",
        "created_at": (datetime.now() - timedelta(days=5)).isoformat(),
        "tracking": "1Z999AA10123456784",
    },
    "CC-4822": {
        "customer_email": "jane@example.com",
        "items": ["SHOE-002"],
        "total": 180.00,
        "status": "processing",
        "created_at": (datetime.now() - timedelta(days=1)).isoformat(),
        "tracking": None,
    },
}

# Mock coupons
MOCK_COUPONS = {
    "SUMMER20": {"discount_percent": 20, "valid": True},
    "NEWUSER10": {"discount_percent": 10, "valid": True},
    "EXPIRED05": {"discount_percent": 5, "valid": False},
}

# Mock store hours
STORE_HOURS = {
    "new_york": {"open": "09:00", "close": "21:00", "timezone": "EST"},
    "los_angeles": {"open": "10:00", "close": "20:00", "timezone": "PST"},
    "chicago": {"open": "09:00", "close": "20:00", "timezone": "CST"},
}


@tool
def search_products(query: str, category: Optional[str] = None, max_price: Optional[float] = None) -> dict:
    """
    Search for products in the ShopSphere catalog.
    
    Args:
        query: Search query (name, description keywords)
        category: Filter by category (e.g., 'shoes', 'apparel', 'outerwear')
        max_price: Maximum price filter (inclusive)
    
    Returns:
        Dictionary with matching products list and total count
    
    Example:
        search_products("running shoes", category="shoes", max_price=200)
    """
    results = []
    for sku, product in MOCK_PRODUCTS.items():
        # Match query
        if query.lower() not in product["name"].lower() and query.lower() not in product["description"].lower():
            continue
        
        # Filter category
        if category and product["category"] != category:
            continue
        
        # Filter price
        if max_price and product["price"] > max_price:
            continue
        
        results.append({
            "sku": sku,
            "name": product["name"],
            "price": product["price"],
            "category": product["category"],
            "in_stock": product["in_stock"],
        })
    
    return {
        "query": query,
        "filters_applied": {"category": category, "max_price": max_price},
        "results": results,
        "total_count": len(results),
    }


@tool
def get_order_status(order_id: str, customer_email: str) -> dict:
    """
    Retrieve order status and details.
    
    Args:
        order_id: Order ID (e.g., 'CC-4821')
        customer_email: Customer's email for verification
    
    Returns:
        Dictionary with order details including status and tracking
    
    Example:
        get_order_status("CC-4821", "john@example.com")
    """
    if order_id not in MOCK_ORDERS:
        return {
            "error": "Order not found",
            "order_id": order_id,
        }
    
    order = MOCK_ORDERS[order_id]
    
    # Verify email matches
    if order["customer_email"].lower() != customer_email.lower():
        return {
            "error": "Email does not match order",
            "order_id": order_id,
        }
    
    return {
        "order_id": order_id,
        "status": order["status"],
        "items": order["items"],
        "total": order["total"],
        "created_at": order["created_at"],
        "tracking_number": order.get("tracking"),
        "message": f"Order {order_id} is currently {order['status']}",
    }


@tool
def apply_coupon(code: str, cart_total: float) -> dict:
    """
    Apply a coupon code to cart and calculate discount.
    
    Args:
        code: Coupon code (e.g., 'SUMMER20')
        cart_total: Total amount in cart before discount
    
    Returns:
        Dictionary with discount amount, new total, and validity
    
    Example:
        apply_coupon("SUMMER20", 200.00)
    """
    if code not in MOCK_COUPONS:
        return {
            "valid": False,
            "code": code,
            "message": "Coupon code not found",
            "original_total": cart_total,
            "discount_amount": 0,
            "new_total": cart_total,
        }
    
    coupon = MOCK_COUPONS[code]
    
    if not coupon["valid"]:
        return {
            "valid": False,
            "code": code,
            "message": "Coupon has expired",
            "original_total": cart_total,
            "discount_amount": 0,
            "new_total": cart_total,
        }
    
    discount_amount = cart_total * (coupon["discount_percent"] / 100)
    new_total = cart_total - discount_amount
    
    return {
        "valid": True,
        "code": code,
        "discount_percent": coupon["discount_percent"],
        "original_total": cart_total,
        "discount_amount": round(discount_amount, 2),
        "new_total": round(new_total, 2),
        "message": f"Coupon {code} applied! You saved ${discount_amount:.2f}",
    }


@tool
def get_store_hours(location: str) -> dict:
    """
    Get store hours for a specific location.
    
    Args:
        location: Store location (e.g., 'new_york', 'los_angeles', 'chicago')
    
    Returns:
        Dictionary with store hours and timezone
    
    Example:
        get_store_hours("new_york")
    """
    location_key = location.lower().replace(" ", "_")
    
    if location_key not in STORE_HOURS:
        available = ", ".join(STORE_HOURS.keys())
        return {
            "error": f"Location not found. Available: {available}",
            "location": location,
        }
    
    hours = STORE_HOURS[location_key]
    return {
        "location": location,
        "open_time": hours["open"],
        "close_time": hours["close"],
        "timezone": hours["timezone"],
        "is_open_now": True,  # Simplified for demo
        "message": f"{location.title()} store is open from {hours['open']} to {hours['close']} {hours['timezone']}",
    }
