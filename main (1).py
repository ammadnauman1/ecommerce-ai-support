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

app = FastAPI(title="Ecommerce AI Support API", version="2.0.0")

best_model = joblib.load(ARTIFACTS_DIR / "best_intent_model.joblib")
vectorizer = joblib.load(ARTIFACTS_DIR / "tfidf_vectorizer.joblib")
label_encoder = joblib.load(ARTIFACTS_DIR / "label_encoder.joblib")

gemini_client = None
if os.environ.get("GEMINI_API_KEY"):
    from google import genai
    gemini_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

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
    store["knowledge_base"] = list(KNOWLEDGE_DOCS)  # always fresh from code
    store.setdefault("support_logs", [])
    _LOCAL_CACHE = store
    return _LOCAL_CACHE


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
    """HARD filter by intent: only docs of the predicted intent (+ general docs)."""
    kb = get_local_data().get("knowledge_base", [])
    allowed = [d for d in kb if d.get("intent_category") in (intent, None)]
    q_words = set(re.findall(r"\w+", query.lower()))
    scored = []
    for d in allowed:
        words = set(re.findall(r"\w+", f"{d['title']} {d['content']}".lower()))
        score = len(q_words & words) / max(1, len(q_words))
        if d.get("intent_category") == intent:
            score += 1.0
        scored.append((score, d))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [{**d, "similarity": round(s, 3)} for s, d in scored[:2]]


# ---------------------------------------------------------------- answers
def format_order(o: dict) -> str:
    items = ", ".join(f"{i.get('qty', 1)} x {i.get('name')}" for i in (o.get("items") or []))
    lines = [f"Order {o['order_number']} is currently **{o.get('status', 'unknown')}**.",
             f"Items: {items}", f"Total: PKR {o.get('total_amount')}"]
    if o.get("tracking_number"):
        lines.append(f"Courier: {o.get('courier_name')} | Tracking: {o['tracking_number']}")
    return "\n".join(lines)


def generate_answer(query, intent, confidence, order_data, docs) -> str:
    kb_context = "\n\n".join(f"[{d['title']}]: {d['content']}" for d in docs) or "No policy matched."
    if gemini_client is None:
        return format_order(order_data) if order_data else docs[0]["content"] if docs else "Please contact support."
    prompt = f"""
You are a helpful ecommerce customer support assistant. Reply briefly in the customer's language.
Use ONLY the order record and knowledge base below. If something is missing, say so and ask for it.
Do not mention other policies that are not relevant to the question.

Detected intent: {intent} ({confidence:.0%})
Order record: {order_data if order_data else "none attached"}
Knowledge base:
{kb_context}

Customer query: {query}
""".strip()
    try:
        r = gemini_client.models.generate_content(model=CHAT_MODEL, contents=prompt)
        if r.text:
            return r.text
    except Exception as exc:
        global LAST_GEMINI_ERROR
        LAST_GEMINI_ERROR = str(exc)[:200]
    return format_order(order_data) if order_data else (docs[0]["content"] if docs else "Please contact support.")


CLARIFY_MSG = ("Sorry, I'm not sure I understood. Is your question about: "
               "1) Order status, 2) Shipping/COD, 3) Return or refund, 4) Cancelling an order? "
               "Please tell me a little more (and your order number, e.g. ORD-1001, if you have one).")


# ---------------------------------------------------------------- models
class SupportRequest(BaseModel):
    query: str = Field(..., min_length=1)
    order_number: Optional[str] = None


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
    return PRODUCTS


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
    product = next((x for x in PRODUCTS if x["name"] == p.product), None)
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
        order_data = lookup_order(order_num)
        # The model is weak when an order id is in the text: if the customer asks
        # about status/location of a found order, treat it as Order Tracking.
        if order_data and re.search(r"\b(where|status|track|tracking|kahan|kab)\b", payload.query.lower()):
            intent, confidence = "Order Tracking", max(confidence, 0.9)
        backend = "supabase" if supabase is not None else "local"

        if confidence < CONFIDENCE_THRESHOLD and not order_data:
            answer, docs, action = CLARIFY_MSG, [], "clarify_or_escalate"
        else:
            docs = retrieve_docs(payload.query, intent)
            action = f"order_lookup:{intent}" if order_data else f"rag_policy:{intent}"
            answer = generate_answer(payload.query, intent, confidence, order_data, docs)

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
    }
