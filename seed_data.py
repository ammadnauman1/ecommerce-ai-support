import json
import math
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

EMBED_MODEL = os.environ.get("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")

supabase_url = os.environ.get("SUPABASE_URL", "").strip()
supabase_key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()
supabase = None
if supabase_url and supabase_key:
    from supabase import create_client
    supabase = create_client(supabase_url, supabase_key)


def get_store_path() -> Path:
    custom = os.environ.get("LOCAL_STORE_PATH")
    if custom:
        return Path(custom)
    if os.environ.get("VERCEL"):
        return Path("/tmp/ecommerce_support_store.json")
    return Path("data/store.json")


def load_local_store() -> dict:
    path = get_store_path()
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"knowledge_base": [], "orders": [], "support_logs": []}


def save_local_store(data: dict) -> None:
    path = get_store_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def cosine_similarity(a, b) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return 0.0 if na == 0.0 or nb == 0.0 else dot / (na * nb)


# intent_category names MUST match the model's classes exactly
# (see model_metadata.json). None = general doc, always allowed.
KNOWLEDGE_DOCS = [
    {"id": 1, "title": "Shipping & Delivery Timelines", "intent_category": "Shipping Information",
     "content": "Standard orders are processed within 24 hours and delivered within 2-4 business days for major cities and 3-5 business days for other areas. Tracking numbers are shared via email/SMS once dispatched. Cash on Delivery (COD) is available on all shipping areas."},
    {"id": 2, "title": "Returns & Exchanges Policy", "intent_category": "Return Request",
     "content": "Customers can request a return or exchange within 7 days of delivery for damaged, defective, or incorrect items. Items must be unused and in original packaging with intact seals/tags."},
    {"id": 3, "title": "Refund Policy", "intent_category": "Refund Inquiry",
     "content": "Refunds are processed within 3-5 business days after the returned item passes quality inspection. Refunds go back to the original payment method; for COD orders we refund via bank transfer."},
    {"id": 4, "title": "Order Cancellation Policy", "intent_category": "Order Cancellation",
     "content": "Orders can be cancelled free of charge before they are packed or handed to the courier. Once shipped, cancellation is no longer possible and a return request can be raised after delivery."},
    {"id": 5, "title": "Payment Methods & COD", "intent_category": "Payment Inquiry",
     "content": "We support Cash on Delivery (COD) as well as online card/bank payments where available. All prices displayed include applicable taxes unless stated otherwise."},
    {"id": 6, "title": "Order Tracking", "intent_category": "Order Tracking",
     "content": "To track an order, share your order number (for example ORD-1001). We will show the current status, courier and tracking number. Statuses: pending, processing, shipped, delivered, cancelled."},
    {"id": 7, "title": "Stock Availability", "intent_category": "Stock Availability",
     "content": "Items shown on the website are in stock unless marked 'Out of stock'. Limited items may sell out quickly; you can order the quantity you need at checkout, subject to available stock."},
    {"id": 8, "title": "Pricing Information", "intent_category": "Price Inquiry",
     "content": "Prices on the website are in PKR and include applicable taxes. Delivery charges, if any, are shown at checkout before you confirm the order."},
    {"id": 9, "title": "Product Information", "intent_category": "Product Inquiry",
     "content": "Product details, specifications and warranty information are listed on each product page. For anything not listed there, our team can help."},
    {"id": 10, "title": "General Support & Escalation", "intent_category": "General Support",
     "content": "For complex billing disputes, damaged parcel claims, or bulk requests, our human support team reviews the case with full order details."},
]

SAMPLE_ORDERS = [
    {"order_number": "ORD-1001", "customer_email": "customer1@example.com", "status": "shipped",
     "tracking_number": "TRK-884920", "courier_name": "Express Courier", "total_amount": 4500.00,
     "items": [{"name": "Wireless Earbuds", "qty": 1, "price": 4500.00}]},
    {"order_number": "ORD-1002", "customer_email": "customer2@example.com", "status": "processing",
     "tracking_number": None, "courier_name": None, "total_amount": 2800.00,
     "items": [{"name": "Smart Desk Lamp", "qty": 1, "price": 2800.00}]},
    {"order_number": "ORD-1003", "customer_email": "customer3@example.com", "status": "delivered",
     "tracking_number": "TRK-771204", "courier_name": "Fast Track", "total_amount": 1500.00,
     "items": [{"name": "Phone Case", "qty": 2, "price": 750.00}]},
    {"order_number": "ORD-1004", "customer_email": "customer4@example.com", "status": "cancelled",
     "tracking_number": None, "courier_name": None, "total_amount": 6200.00,
     "items": [{"name": "Bluetooth Speaker", "qty": 1, "price": 6200.00}]},
]

# Products for the "Place Test Order" form
PRODUCTS = [
    {"name": "Wireless Earbuds", "price": 4500.00},
    {"name": "Smart Desk Lamp", "price": 2800.00},
    {"name": "Phone Case", "price": 750.00},
    {"name": "Bluetooth Speaker", "price": 6200.00},
    {"name": "Cotton T-Shirt", "price": 1200.00},
]


def seed():
    """Optional: push sample orders to Supabase (if configured)."""
    if supabase is None:
        print("Supabase not configured; app will use the local store.")
        return
    for order in SAMPLE_ORDERS:
        supabase.table("orders").upsert(order, on_conflict="order_number").execute()
        print(f"Upserted order: {order['order_number']}")


if __name__ == "__main__":
    seed()
