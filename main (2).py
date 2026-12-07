import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import joblib
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from pipeline import Index, parse_products
from ui import HOME_HTML
from seed_data import (
    KNOWLEDGE_DOCS,
    PRODUCTS,
    SAMPLE_ORDERS,
    load_local_store,
    save_local_store,
    supabase,
)

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = BASE_DIR / "artifacts"
# Below this confidence the bot asks a clarifying question instead of guessing
CONFIDENCE_THRESHOLD = float(os.environ.get("CONFIDENCE_THRESHOLD", "0.75"))
CHAT_MODEL = os.environ.get("GEMINI_CHAT_MODEL", "gemini-2.5-flash")

app = FastAPI(title="Ecommerce Intelligent Support & Knowledge Pipeline 2.0", version="2.0.0")

best_model = joblib.load(ARTIFACTS_DIR / "best_intent_model.joblib")
vectorizer = joblib.load(ARTIFACTS_DIR / "tfidf_vectorizer.joblib")
label_encoder = joblib.load(ARTIFACTS_DIR / "label_encoder.joblib")

gemini_client = None
if os.environ.get("GEMINI_API_KEY"):
    from google import genai
    gemini_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

INDEX = Index()
_LOCAL_CACHE: Optional[dict] = None
LAST_GEMINI_ERROR: Optional[str] = None


# ---------------------------------------------------------------- storage
def get_local_data() -> dict:
    global _LOCAL_CACHE
    if _LOCAL_CACHE is not None:
        return _LOCAL_CACHE
    store = load_local_store()
    if not store.get("orders"):
        store["orders"] = list(SAMPLE_ORDERS)
    store["knowledge_base"] = list(KNOWLEDGE_DOCS) + list(store.get("policy_docs", []))
    store.setdefault("support_logs", [])
    _LOCAL_CACHE = store
    return _LOCAL_CACHE



def get_products() -> list[dict]:
    """Module 1: product catalog = built-in products + products ingested by the admin."""
    merged = {p["name"]: p for p in PRODUCTS}
    for p in get_local_data().get("products", []):
        merged[p["name"]] = p
    return list(merged.values())


def embed_texts(texts: list[str]) -> list[list[float]]:
    from google.genai import types
    res = gemini_client.models.embed_content(
        model=os.environ.get("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001"),
        contents=texts, config=types.EmbedContentConfig(output_dimensionality=768))
    return [list(e.values) for e in res.embeddings]


def ensure_index(force: bool = False) -> None:
    """Modules 3-5: policy docs -> chunks -> vectors (rebuilt when docs change)."""
    if force or not INDEX.chunks:
        INDEX.build(get_local_data()["knowledge_base"], embed_texts if gemini_client else None)

def _order_num(o: dict) -> int:
    m = re.search(r"(\d+)", str(o.get("order_number", "")))
    return int(m.group(1)) if m else 0


def list_orders() -> list[dict]:
    orders = []
    if supabase is not None:
        try:
            res = supabase.table("orders").select("*").execute()
            orders = res.data or []
        except Exception:
            orders = []
    local = get_local_data().get("orders", [])
    seen = {o.get("order_number") for o in orders}
    orders += [o for o in local if o.get("order_number") not in seen]
    return sorted(orders, key=_order_num, reverse=True)


def lookup_order(order_number: Optional[str]) -> Optional[dict]:
    if not order_number:
        return None
    if supabase is not None:
        try:
            res = supabase.table("orders").select("*").eq("order_number", order_number).limit(1).execute()
            if res.data:
                return res.data[0]
        except Exception:
            pass
    for o in get_local_data().get("orders", []):
        if str(o.get("order_number", "")).upper() == order_number.upper():
            return o
    return None


def save_support_log(entry: dict) -> None:
    if supabase is not None:
        try:
            supabase.table("support_logs").insert(entry).execute()
            return
        except Exception:
            pass
    store = get_local_data()
    store.setdefault("support_logs", []).append(entry)
    try:
        save_local_store(store)
    except Exception:
        pass


# ---------------------------------------------------------------- intent
def extract_order_number(text: str, explicit_order: Optional[str]) -> Optional[str]:
    if explicit_order and explicit_order.strip():
        return explicit_order.strip().upper()
    m = re.search(r"\b(ORD-\d+)\b", text.upper())
    return m.group(1) if m else None


def classify_intent(query: str) -> tuple[str, float]:
    X = vectorizer.transform([query])
    probs = best_model.predict_proba(X)[0]
    idx = int(probs.argmax())
    intent = str(label_encoder.inverse_transform([idx])[0])
    return intent, float(probs[idx])


def retrieve_docs(query: str, intent: str) -> list[dict]:
    """Module 6: semantic retrieval of the best matching policy chunks."""
    ensure_index()
    return INDEX.search(query, k=3, intent=intent)


# ---------------------------------------------------------------- answers
def format_order(o: dict) -> str:
    items = ", ".join(f"{i.get('qty', 1)} x {i.get('name')}" for i in (o.get("items") or []))
    lines = [f"Order {o['order_number']} is currently **{o.get('status', 'unknown')}**.",
             f"Items: {items}", f"Total: PKR {o.get('total_amount')}"]
    if o.get("tracking_number"):
        lines.append(f"Courier: {o.get('courier_name')} | Tracking: {o['tracking_number']}")
    return "\n".join(lines)


def generate_answer(query, intent, confidence, order_data, docs, history=None) -> str:
    fallback = (format_order(order_data) if order_data
                else (docs[0]["content"] if docs and confidence >= CONFIDENCE_THRESHOLD else CLARIFY_MSG))
    if gemini_client is None:
        return fallback
    top = "\n".join(f"- {d['title']}: {d['content']}" for d in docs)
    others = "\n".join(f"- {d['title']}: {d['content']}" for d in get_local_data()["knowledge_base"]
                       if d["id"] not in {x.get("id") for x in docs})
    products = "\n".join(f"- {p['name']}: PKR {p['price']:.0f}" for p in get_products())
    convo = "\n".join(f"{'Customer' if h.get('role') == 'user' else 'Assistant'}: {h.get('text', '')}"
                      for h in (history or [])[-6:])
    prompt = f"""
You are the friendly customer support assistant of an online store (project: Ecommerce Intelligent Support & Knowledge Pipeline 2.0).
Reply in the SAME language and style the customer uses (English, Urdu, or Roman Urdu). Keep replies short, warm and clear.
You can handle greetings and small talk politely, then steer back to how you can help.
For facts about orders, prices, stock-less product info and policies use ONLY the data below. Never invent order details, prices or policies.
If the answer is not in the data, say you don't have that information and offer to connect them to a human agent (the customer can press "Talk to human").
If the customer asks about an order but gave no order number, ask for it (format ORD-1001).

Intent classifier hint (may be wrong, use your judgement): {intent} ({confidence:.0%})

Order record: {order_data if order_data else "none attached"}

Most relevant policies:
{top or "none"}

Other policies:
{others or "none"}

Products and prices (PKR):
{products}

Conversation so far:
{convo or "(first message)"}

Customer: {query}
Assistant:""".strip()
    global LAST_GEMINI_ERROR
    try:
        r = gemini_client.models.generate_content(model=CHAT_MODEL, contents=prompt)
        if r.text:
            LAST_GEMINI_ERROR = None
            return r.text.strip()
    except Exception as exc:
        LAST_GEMINI_ERROR = str(exc)[:200]
    return fallback


CLARIFY_MSG = ("Sorry, I'm not sure I understood. Is your question about: "
               "1) Order status, 2) Shipping/COD, 3) Return or refund, 4) Cancelling an order? "
               "Please tell me a little more (and your order number, e.g. ORD-1001, if you have one).")


# ---------------------------------------------------------------- models
class SupportRequest(BaseModel):
    query: str = Field(..., min_length=1)
    order_number: Optional[str] = None
    history: list[dict] = []  # [{"role": "user"|"bot", "text": "..."}]


class SupportResponse(BaseModel):
    predicted_intent: str
    confidence: float
    routed_action: str
    order_data: Optional[dict] = None
    retrieved_docs: list[dict] = []
    answer: str
    storage_backend: str = "local"


class OrderRequest(BaseModel):
    customer_name: str = Field(..., min_length=1)
    phone: str = Field(..., min_length=3)
    address: str = Field(..., min_length=3)
    product: str
    quantity: int = Field(1, ge=1, le=50)


# ---------------------------------------------------------------- routes
@app.get("/products")
def products():
    return get_products()


@app.get("/orders")
def orders():
    return list_orders()[:10]


@app.get("/orders/{order_number}")
def get_order(order_number: str):
    o = lookup_order(order_number.upper())
    if not o:
        raise HTTPException(status_code=404, detail="Order not found")
    return o


@app.post("/orders")
def create_order(p: OrderRequest):
    product = next((x for x in get_products() if x["name"] == p.product), None)
    if not product:
        raise HTTPException(status_code=400, detail="Unknown product")
    all_orders = list_orders()
    next_no = max([_order_num(o) for o in all_orders] + [1000]) + 1
    order = {
        "order_number": f"ORD-{next_no}",
        "customer_email": f"{p.phone}@test.local",
        "status": "processing",
        "tracking_number": None,
        "courier_name": None,
        "total_amount": product["price"] * p.quantity,
        "items": [{"name": product["name"], "qty": p.quantity, "price": product["price"]}],
    }
    extra = {"customer_name": p.customer_name, "phone": p.phone, "address": p.address,
             "payment_method": "COD", "created_at": datetime.now(timezone.utc).isoformat()}
    saved = False
    if supabase is not None:
        for payload in ({**order, **extra}, order):  # retry without extra columns if table lacks them
            try:
                supabase.table("orders").insert(payload).execute()
                saved = True
                break
            except Exception:
                continue
    if not saved:
        store = get_local_data()
        store["orders"].append({**order, **extra})
        try:
            save_local_store(store)
        except Exception:
            pass
    return order


@app.get("/health")
def health():
    return {"status": "ok", "confidence_threshold": CONFIDENCE_THRESHOLD,
            "supabase": supabase is not None, "gemini": gemini_client is not None,
            "last_gemini_error": LAST_GEMINI_ERROR}


@app.post("/support/query", response_model=SupportResponse)
def handle_support_query(payload: SupportRequest):
    try:
        intent, confidence = classify_intent(payload.query)
        order_num = extract_order_number(payload.query, payload.order_number)
        if not order_num:  # remember an order number mentioned earlier in this chat
            for h in reversed(payload.history[-6:]):
                m = re.search(r"\b(ORD-\d+)\b", str(h.get("text", "")).upper())
                if m:
                    order_num = m.group(1)
                    break
        order_data = lookup_order(order_num)
        if order_data and re.search(r"\b(where|status|track|tracking|kahan|kab)\b", payload.query.lower()):
            intent, confidence = "Order Tracking", max(confidence, 0.9)
        backend = "supabase" if supabase is not None else "local"

        docs = retrieve_docs(payload.query, intent)
        low = confidence < CONFIDENCE_THRESHOLD and not order_data
        if gemini_client is None and low:
            answer, docs, action = CLARIFY_MSG, [], "clarify_or_escalate"
        else:
            action = ("clarify_or_escalate" if low else
                      f"order_lookup:{intent}" if order_data else f"rag_policy:{intent}")
            answer = generate_answer(payload.query, intent, confidence, order_data, docs, payload.history)

        save_support_log({"query": payload.query, "predicted_intent": intent,
                          "confidence": round(confidence, 4), "routed_action": action,
                          "retrieved_doc_ids": [d["id"] for d in docs if "id" in d], "answer": answer})
        return SupportResponse(predicted_intent=intent, confidence=round(confidence, 4),
                               routed_action=action, order_data=order_data,
                               retrieved_docs=docs, answer=answer, storage_backend=backend)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/", response_class=HTMLResponse)
def home():
    return HOME_HTML

# ---------------------------------------------------------------- admin / analytics
from collections import Counter  # noqa: E402


class StatusUpdate(BaseModel):
    status: str


class FeedbackIn(BaseModel):
    query: str = ""
    answer: str = ""
    rating: str


class EscalateIn(BaseModel):
    query: str = ""
    answer: str = ""


@app.patch("/orders/{order_number}/status")
def update_status(order_number: str, body: StatusUpdate):
    order_number = order_number.upper()
    if body.status not in ("pending", "processing", "shipped", "delivered", "cancelled"):
        raise HTTPException(status_code=400, detail="Invalid status")
    extra = {}
    if body.status == "shipped":
        extra = {"tracking_number": "TRK-" + order_number[-4:] + "77", "courier_name": "Express Courier"}
    done = False
    if supabase is not None:
        try:
            res = supabase.table("orders").update({"status": body.status, **extra}).eq("order_number", order_number).execute()
            done = bool(res.data)
        except Exception:
            done = False
    store = get_local_data()
    for o in store["orders"]:
        if o.get("order_number") == order_number:
            o["status"] = body.status
            for k, v in extra.items():
                if not o.get(k):
                    o[k] = v
            done = True
    if done:
        try:
            save_local_store(store)
        except Exception:
            pass
        return {"order_number": order_number, "status": body.status}
    raise HTTPException(status_code=404, detail="Order not found")


@app.post("/feedback")
def feedback(body: FeedbackIn):
    store = get_local_data()
    store.setdefault("feedback", []).append(body.model_dump())
    try:
        save_local_store(store)
    except Exception:
        pass
    return {"ok": True}


@app.post("/escalate")
def escalate(body: EscalateIn):
    store = get_local_data()
    tickets = store.setdefault("tickets", [])
    ticket = {"ticket_id": f"TKT-{100 + len(tickets) + 1}", "query": body.query, "answer": body.answer}
    tickets.append(ticket)
    try:
        save_local_store(store)
    except Exception:
        pass
    save_support_log({"query": body.query, "predicted_intent": "Human Escalation", "confidence": 1.0,
                      "routed_action": "escalated", "retrieved_doc_ids": [], "answer": ticket["ticket_id"]})
    return ticket


def get_logs(limit: int = 500) -> list[dict]:
    logs = []
    if supabase is not None:
        try:
            logs = supabase.table("support_logs").select("*").limit(limit).execute().data or []
        except Exception:
            logs = []
    return logs + list(get_local_data().get("support_logs", []))


@app.get("/analytics")
def analytics():
    logs = get_logs()
    total = len(logs)
    bad = sum(1 for l in logs if l.get("routed_action") in ("clarify_or_escalate", "escalated"))
    confs = [float(l.get("confidence") or 0) for l in logs]
    store = get_local_data()
    fb = store.get("feedback", [])
    return {
        "total_queries": total,
        "resolution_rate": round(100 * (total - bad) / total) if total else 0,
        "avg_confidence": round(100 * sum(confs) / len(confs)) if confs else 0,
        "total_orders": len(list_orders()),
        "intents": dict(Counter(l.get("predicted_intent", "?") for l in logs)),
        "feedback_up": sum(1 for f in fb if f.get("rating") == "up"),
        "feedback_down": sum(1 for f in fb if f.get("rating") == "down"),
        "tickets": store.get("tickets", [])[-5:],
        "recent": list(reversed(logs[-8:])),
        "trend": [round(100 * c) for c in confs[-20:]],
        "trend_count": [i + 1 for i in range(min(total, 20))],
    }


# ---------------------------------------------------------------- pipeline admin
class ProductsIn(BaseModel):
    text: str


class PolicyIn(BaseModel):
    title: str = Field(..., min_length=2)
    content: str = Field(..., min_length=10)
    intent_category: Optional[str] = None


def _persist():
    try:
        save_local_store(get_local_data())
    except Exception:
        pass


@app.post("/pipeline/products")
def ingest_products(body: ProductsIn):
    items = parse_products(body.text)
    if not items:
        raise HTTPException(status_code=400, detail="Use lines like: Wireless Earbuds, 4500")
    store = get_local_data()
    cur = {p["name"]: p for p in store.get("products", [])}
    for p in items:
        cur[p["name"]] = p
    store["products"] = list(cur.values())
    _persist()
    return {"added": len(items), "total_products": len(get_products())}


@app.post("/pipeline/policy")
def ingest_policy(body: PolicyIn):
    store = get_local_data()
    docs = store.setdefault("policy_docs", [])
    new = {"id": 100 + len(docs) + 1, "title": body.title, "content": body.content,
           "intent_category": body.intent_category or None}
    docs.append(new)
    store["knowledge_base"] = list(KNOWLEDGE_DOCS) + docs
    _persist()
    ensure_index(force=True)
    return {"added": new["title"], "chunks": len(INDEX.chunks), "method": INDEX.method}


@app.post("/pipeline/rebuild")
def rebuild():
    ensure_index(force=True)
    return {"chunks": len(INDEX.chunks), "method": INDEX.method}


@app.get("/pipeline/search")
def pipeline_search(q: str):
    ensure_index()
    return INDEX.search(q, k=3)


@app.get("/pipeline/status")
def pipeline_status():
    ensure_index()
    orders_all = list_orders()
    return {
        "products": len(get_products()),
        "orders": len(orders_all),
        "orders_by_status": dict(Counter(o.get("status", "?") for o in orders_all)),
        "policy_docs": len(get_local_data()["knowledge_base"]),
        "chunks": len(INDEX.chunks),
        "embedding_method": INDEX.method,
        "vector_size": INDEX.dim,
        "llm": CHAT_MODEL if gemini_client else "off",
        "chunk_preview": [{"chunk_id": c["chunk_id"], "title": c["title"], "text": c["content"]} for c in INDEX.chunks[:6]],
    }
