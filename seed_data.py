import json
import math
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from supabase import create_client

load_dotenv()

EMBED_MODEL = os.environ.get("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
gemini_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

supabase_url = os.environ.get("SUPABASE_URL", "").strip()
supabase_key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()
supabase = create_client(supabase_url, supabase_key) if (supabase_url and supabase_key) else None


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


def get_embedding(text: str) -> list[float]:
    res = gemini_client.models.embed_content(
        model=EMBED_MODEL,
        contents=text,
        config=types.EmbedContentConfig(output_dimensionality=768),
    )
    return list(res.embeddings[0].values)


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


KNOWLEDGE_DOCS = [
    {
        "id": 1,
        "title": "Shipping & Delivery Timelines",
        "intent_category": "Shipping Inquiry",
        "content": "Standard orders are processed within 24 hours and delivered within 2-4 business days for major cities and 3-5 business days for other areas. Tracking numbers are shared via email/SMS once dispatched.",
        "metadata": {"category": "shipping"},
    },
    {
        "id": 2,
        "title": "Returns, Exchanges & Refunds Policy",
        "intent_category": "Return Request",
        "content": "Customers can request a return or exchange within 7 days of delivery provided the item is unused, in original packaging, and with intact seals/tags. Refunds are processed within 3-5 business days after quality inspection.",
        "metadata": {"category": "returns"},
    },
    {
        "id": 3,
        "title": "Order Cancellation Policy",
        "intent_category": "Cancel Order",
        "content": "Orders can be cancelled free of charge before they are packed or handed over to the courier. Once shipped, cancellation is no longer possible and a return request can be raised after delivery.",
        "metadata": {"category": "cancellation"},
    },
    {
        "id": 4,
        "title": "Payment Methods & Cash on Delivery",
        "intent_category": "Payment Inquiry",
        "content": "We support Cash on Delivery (COD) as well as online card/bank payments where available. All prices displayed include applicable taxes unless stated otherwise.",
        "metadata": {"category": "payment"},
    },
    {
        "id": 5,
        "title": "General Support & Escalation",
        "intent_category": None,
        "content": "For complex billing disputes, damaged parcel claims, or custom bulk requests, our human support team reviews the case with full order details and context.",
        "metadata": {"category": "general"},
    },
]

SAMPLE_ORDERS = [
    {
        "order_number": "ORD-1001",
        "customer_email": "customer1@example.com",
        "status": "shipped",
        "tracking_number": "TRK-884920",
        "courier_name": "Express Courier",
        "total_amount": 4500.00,
        "items": [{"name": "Wireless Earbuds", "qty": 1, "price": 4500.00}],
    },
    {
        "order_number": "ORD-1002",
        "customer_email": "customer2@example.com",
        "status": "processing",
        "tracking_number": None,
        "courier_name": None,
        "total_amount": 2800.00,
        "items": [{"name": "Smart Desk Lamp", "qty": 1, "price": 2800.00}],
    },
]


def seed_local() -> dict:
    store = load_local_store()
    kb_records = []
    for idx, doc in enumerate(KNOWLEDGE_DOCS, start=1):
        emb = get_embedding(f"{doc['title']}\n{doc['content']}")
        kb_records.append({**doc, "id": doc.get("id", idx), "embedding": emb})
        print(f"[Local Store] Prepared KB doc: {doc['title']}")

    store["knowledge_base"] = kb_records
    store["orders"] = SAMPLE_ORDERS
    store.setdefault("support_logs", [])
    save_local_store(store)
    print(f"[Local Store] Saved to {get_store_path()}")
    return store


def seed():
    if supabase is not None:
        try:
            for doc in KNOWLEDGE_DOCS:
                emb = get_embedding(f"{doc['title']}\n{doc['content']}")
                supabase.table("support_knowledge_base").insert(
                    {
                        "title": doc["title"],
                        "intent_category": doc["intent_category"],
                        "content": doc["content"],
                        "metadata": doc["metadata"],
                        "embedding": emb,
                    }
                ).execute()
                print(f"Inserted KB doc: {doc['title']}")

            for order in SAMPLE_ORDERS:
                supabase.table("orders").upsert(order, on_conflict="order_number").execute()
                print(f"Upserted order: {order['order_number']}")
            return
        except Exception as exc:
            print(f"Supabase unreachable ({exc}), falling back to local store...")

    seed_local()


if __name__ == "__main__":
    seed()