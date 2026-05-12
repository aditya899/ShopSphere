# ShopSphere API Examples

## Getting Started

### 1. Basic Agent - Simple Product Search

```bash
curl -X POST http://localhost:8000/query/basic \
  -H "Content-Type: application/json" \
  -d '{"query": "I am looking for running shoes under $150"}'
```

### 2. Basic Agent - Order Tracking

```bash
curl -X POST http://localhost:8000/query/basic \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the status of order #CC-4821? My email is john@example.com"}'
```

### 3. Basic Agent - Apply Coupon

```bash
curl -X POST http://localhost:8000/query/basic \
  -H "Content-Type: application/json" \
  -d '{"query": "Apply coupon SUMMER20 to a $200 cart"}'
```

## Deep Agent - With Web Search

### 4. Internet Search - Trending Products

```bash
curl -X POST http://localhost:8000/query/deep \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the top trending sneaker brands right now?", "use_web_search": true}'
```

### 5. Compound Query - Search + Coupon

```bash
curl -X POST http://localhost:8000/query/deep \
  -H "Content-Type: application/json" \
  -d '{"query": "Find trending running shoes under $150 and apply coupon SUMMER20 to a $200 cart"}'
```

## Multi-Agent Orchestrator

### 6. Product Query (Routes to Product Agent)

```bash
curl -X POST http://localhost:8000/query/orchestrator \
  -H "Content-Type: application/json" \
  -d '{"query": "Search for blue winter jackets"}'
```

### 7. Order Query (Routes to Order Agent)

```bash
curl -X POST http://localhost:8000/query/orchestrator \
  -H "Content-Type: application/json" \
  -d '{"query": "Track my order #CC-4821"}'
```

### 8. Ambiguous Query (Defaults to Product Agent)

```bash
curl -X POST http://localhost:8000/query/orchestrator \
  -H "Content-Type: application/json" \
  -d '{"query": "I want to find something"}'
```

## Specialized Endpoints

### 9. Direct Product Search

```bash
curl -X POST "http://localhost:8000/search/products?query=shoes&category=shoes&max_price=150"
```

### 10. Direct Order Tracking

```bash
curl -X POST "http://localhost:8000/orders/track?order_id=CC-4821&email=john@example.com"
```

### 11. Direct Coupon Application

```bash
curl -X POST "http://localhost:8000/coupons/apply?code=SUMMER20&cart_total=200"
```

## Python SDK Examples

```python
import requests

API_URL = "http://localhost:8000"

# Basic agent query
response = requests.post(
    f"{API_URL}/query/basic",
    json={"query": "Find running shoes under $150"}
)
print(response.json()["response"])

# Deep agent with web search
response = requests.post(
    f"{API_URL}/query/deep",
    json={
        "query": "What are trending sneakers?",
        "use_web_search": True
    }
)
print(response.json()["response"])

# Multi-agent orchestrator
response = requests.post(
    f"{API_URL}/query/orchestrator",
    json={"query": "Track order #CC-4821"}
)
print(f"Agent used: {response.json()['agent_type']}")
print(f"Response: {response.json()['response']}")
```

## Response Format

All endpoints return JSON with the following structure:

```json
{
  "query": "user query here",
  "response": "agent response here",
  "agent_type": "basic|deep|orchestrator|product|order",
  "timestamp": "2024-05-06T10:30:45.123456",
  "success": true,
  "metadata": {
    "iterations": 3,
    "routing_agent": "product"
  }
}
```

## Available Test Data

### Products
- SHOE-001: Nike Air Force 1 - $120
- SHOE-002: Adidas Ultra Boost - $180
- TSHIRT-001: Cotton T-Shirt - $29.99
- JACKET-001: Winter Jacket - $199.99

### Orders
- CC-4821: john@example.com - Shipped
- CC-4822: jane@example.com - Processing

### Coupons
- SUMMER20: 20% off (valid)
- NEWUSER10: 10% off (valid)
- EXPIRED05: 5% off (expired)

### Store Locations
- new_york: 09:00-21:00 EST
- los_angeles: 10:00-20:00 PST
- chicago: 09:00-20:00 CST
