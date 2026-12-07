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
    st = get_settings()
    fallback = (format_order(order_data) if order_data
                else (docs[0]["content"] if docs and confidence >= thr() else CLARIFY_MSG))
    if gemini_client is None:
        return fallback
    top = "\n".join(f"- {d['title']}: {d['content']}" for d in docs)
    others = "\n".join(f"- {d['title']}: {d['content']}" for d in get_local_data()["knowledge_base"]
                       if d["id"] not in {x.get("id") for x in docs})
    products = "\n".join(f"- {p['name']}: PKR {p['price']:.0f}" for p in get_products())
    convo = "\n".join(f"{'Customer' if h.get('role') == 'user' else 'Assistant'}: {h.get('text', '')}"
                      for h in (history or [])[-6:])
    prompt = f"""
You are {st["bot_name"]}, the customer support assistant of "{st["business_name"]}". Your tone: {TONES.get(st["tone"], TONES["friendly"])}.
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
    session_id: Optional[str] = None
    customer_name: Optional[str] = None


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
    return {"status": "ok", "confidence_threshold": thr(),
            "supabase": supabase is not None, "gemini": gemini_client is not None,
            "last_gemini_error": LAST_GEMINI_ERROR}


@app.post("/support/query", response_model=SupportResponse)
def handle_support_query(payload: SupportRequest):
    try:
        backend = "supabase" if supabase is not None else "local"
        sid = (payload.session_id or "").strip()[:40] or None
        conv, history = None, payload.history
        if sid:
            conv = get_or_create_conv(sid, payload.customer_name)
            history = [{"role": "user" if x["role"] == "user" else "bot", "text": x["text"]}
                       for x in conv["messages"][-6:]]
            add_msg(conv, "user", payload.query)
            if conv.get("mode") == "human":
                conv_save(conv)
                return SupportResponse(predicted_intent="Human Handoff", confidence=1.0,
                                       routed_action="human_handoff", storage_backend=backend,
                                       answer="A human agent is handling your chat and will reply here shortly.")

        intent, confidence = classify_intent(payload.query)
        order_num = extract_order_number(payload.query, payload.order_number)
        if not order_num:  # remember an order number mentioned earlier in this chat
            for h in reversed(history[-6:]):
                mt = re.search(r"\b(ORD-\d+)\b", str(h.get("text", "")).upper())
                if mt:
                    order_num = mt.group(1)
                    break
        order_data = lookup_order(order_num)
        if order_data and re.search(r"\b(where|status|track|tracking|kahan|kab)\b", payload.query.lower()):
            intent, confidence = "Order Tracking", max(confidence, 0.9)

        docs = retrieve_docs(payload.query, intent)
        low = confidence < thr() and not order_data
        if gemini_client is None and low:
            answer, docs, action = CLARIFY_MSG, [], "clarify_or_escalate"
        else:
            action = ("clarify_or_escalate" if low else
                      f"order_lookup:{intent}" if order_data else f"rag_policy:{intent}")
            answer = generate_answer(payload.query, intent, confidence, order_data, docs, history)

        save_support_log({"query": payload.query, "predicted_intent": intent,
                          "confidence": round(confidence, 4), "routed_action": action,
                          "retrieved_doc_ids": [d["id"] for d in docs if "id" in d], "answer": answer})
        if conv is not None:
            add_msg(conv, "bot", answer, {"intent": intent, "confidence": round(confidence, 2), "action": action})
            conv_save(conv)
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
    session_id: Optional[str] = None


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
    ticket = {"ticket_id": f"TKT-{100 + len(tickets) + 1}", "query": body.query, "answer": body.answer,
              "session_id": body.session_id}
    tickets.append(ticket)
    _persist()
    save_support_log({"query": body.query, "predicted_intent": "Human Escalation", "confidence": 1.0,
                      "routed_action": "escalated", "retrieved_doc_ids": [], "answer": ticket["ticket_id"]})
    if body.session_id:
        conv = conv_get(body.session_id)
        if conv:
            conv["mode"], conv["escalated"], conv["status"] = "human", True, "open"
            conv["ticket"] = ticket["ticket_id"]
            add_msg(conv, "bot", f"A human agent will review your case. Your ticket number is **{ticket['ticket_id']}**.",
                    {"action": "escalated"})
            conv_save(conv)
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
        **inbox_stats(),
        "sentiment": (round(100 * sum(1 for f in fb if f.get("rating") == "up") / len(fb)) if fb else None),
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


# ================================================================ inbox / settings / team
import secrets  # noqa: E402

TONES = {"friendly": "friendly and warm", "formal": "formal and professional", "concise": "very short and to the point"}
DEFAULT_SETTINGS = {
    "business_name": "My Online Store",
    "bot_name": "Support AI",
    "greeting": "Hi! I can track your orders and answer questions about shipping, returns, refunds and payments. How can I help?",
    "tone": "friendly",
    "threshold": CONFIDENCE_THRESHOLD,
    "handoff": True,
}
DEFAULT_TEAM = [{"name": "Admin", "role": "Owner"}, {"name": "Support Agent", "role": "Agent"}]
_SETTINGS_CACHE: dict = {"t": 0.0, "v": None}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def kv_get(key: str, default):
    if supabase is not None:
        try:
            r = supabase.table("app_state").select("value").eq("key", key).limit(1).execute()
            if r.data:
                return r.data[0]["value"]
        except Exception:
            pass
    return get_local_data().get("kv", {}).get(key, default)


def kv_set(key: str, value) -> None:
    if supabase is not None:
        try:
            supabase.table("app_state").upsert({"key": key, "value": value}, on_conflict="key").execute()
        except Exception:
            pass
    get_local_data().setdefault("kv", {})[key] = value
    _persist()


def get_settings() -> dict:
    import time
    if _SETTINGS_CACHE["v"] is not None and time.time() - _SETTINGS_CACHE["t"] < 15:
        return _SETTINGS_CACHE["v"]
    v = {**DEFAULT_SETTINGS, **kv_get("settings", {})}
    _SETTINGS_CACHE.update(t=time.time(), v=v)
    return v


def thr() -> float:
    try:
        return float(get_settings()["threshold"])
    except Exception:
        return CONFIDENCE_THRESHOLD


def conv_get(sid: str) -> Optional[dict]:
    if supabase is not None:
        try:
            r = supabase.table("conversations").select("data").eq("id", sid).limit(1).execute()
            if r.data:
                return r.data[0]["data"]
        except Exception:
            pass
    return get_local_data().setdefault("conversations", {}).get(sid)


def conv_save(c: dict) -> None:
    c["updated"] = _now()
    if supabase is not None:
        try:
            supabase.table("conversations").upsert({"id": c["id"], "data": c}, on_conflict="id").execute()
        except Exception:
            pass
    get_local_data().setdefault("conversations", {})[c["id"]] = c
    _persist()


def conv_list() -> list[dict]:
    out = dict(get_local_data().get("conversations", {}))
    if supabase is not None:
        try:
            for r in supabase.table("conversations").select("data").limit(200).execute().data or []:
                out[r["data"]["id"]] = r["data"]
        except Exception:
            pass
    return sorted(out.values(), key=lambda c: c.get("updated", ""), reverse=True)


def add_msg(conv: dict, role: str, text: str, meta: Optional[dict] = None) -> None:
    conv["messages"].append({"role": role, "text": text, "ts": _now(), "meta": meta or {}})


def get_or_create_conv(sid: str, name: Optional[str] = None) -> dict:
    conv = conv_get(sid)
    if conv:
        return conv
    conv = {"id": sid, "name": (name or "").strip() or f"Visitor {sid[-4:].upper()}", "source": "Web Chat",
            "messages": [], "mode": "ai", "escalated": False, "status": "open", "assignee": None,
            "created": _now(), "updated": _now()}
    return conv


def conv_summary(c: dict) -> dict:
    last = c["messages"][-1] if c.get("messages") else {"text": "", "role": ""}
    return {"id": c["id"], "name": c.get("name"), "source": c.get("source", "Web Chat"), "last": last.get("text", ""),
            "last_role": last.get("role", ""), "updated": c.get("updated"), "escalated": bool(c.get("escalated")),
            "mode": c.get("mode", "ai"), "status": c.get("status", "open"), "assignee": c.get("assignee"),
            "count": len(c.get("messages", [])), "demo": bool(c.get("demo"))}


def inbox_stats() -> dict:
    convs = conv_list()
    now = datetime.now(timezone.utc)
    active = 0
    for c in convs:
        try:
            if (now - datetime.fromisoformat(c["updated"])).total_seconds() < 1800:
                active += 1
        except Exception:
            pass
    return {"conversations": len(convs), "active_sessions": active,
            "escalated_open": sum(1 for c in convs if c.get("escalated") and c.get("status") != "resolved")}


class SettingsIn(BaseModel):
    business_name: Optional[str] = None
    bot_name: Optional[str] = None
    greeting: Optional[str] = None
    tone: Optional[str] = None
    threshold: Optional[float] = None
    handoff: Optional[bool] = None


class ReplyIn(BaseModel):
    text: str = Field(..., min_length=1)
    agent: str = "Admin"


class ConvPatch(BaseModel):
    status: Optional[str] = None
    mode: Optional[str] = None
    assignee: Optional[str] = None


class MemberIn(BaseModel):
    name: str = Field(..., min_length=1)
    role: str = "Agent"


@app.get("/settings")
def read_settings():
    return get_settings()


@app.post("/settings")
def write_settings(body: SettingsIn):
    cur = dict(get_settings())
    for k, v in body.model_dump().items():
        if v is None:
            continue
        if k == "threshold":
            v = min(0.95, max(0.1, float(v)))
        if k == "tone" and v not in TONES:
            continue
        cur[k] = v
    kv_set("settings", cur)
    _SETTINGS_CACHE.update(t=0.0, v=None)
    return get_settings()


@app.get("/conversations")
def conversations():
    return [conv_summary(c) for c in conv_list()]


@app.get("/conversations/{sid}")
def conversation(sid: str):
    c = conv_get(sid)
    if not c:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return c


@app.post("/conversations/{sid}/reply")
def agent_reply(sid: str, body: ReplyIn):
    c = conv_get(sid)
    if not c:
        raise HTTPException(status_code=404, detail="Conversation not found")
    add_msg(c, "agent", body.text, {"agent": body.agent})
    c["mode"], c["status"] = "human", "open"
    if not c.get("assignee"):
        c["assignee"] = body.agent
    conv_save(c)
    return conv_summary(c)


@app.patch("/conversations/{sid}")
def patch_conversation(sid: str, body: ConvPatch):
    c = conv_get(sid)
    if not c:
        raise HTTPException(status_code=404, detail="Conversation not found")
    if body.status in ("open", "resolved"):
        c["status"] = body.status
    if body.mode in ("ai", "human"):
        c["mode"] = body.mode
    if body.assignee is not None:
        c["assignee"] = body.assignee or None
    conv_save(c)
    return conv_summary(c)


@app.get("/team")
def team():
    members = kv_get("team", DEFAULT_TEAM)
    convs = conv_list()
    return [{**mb, "assigned": sum(1 for c in convs if c.get("assignee") == mb["name"] and c.get("status") != "resolved")}
            for mb in members]


@app.post("/team")
def add_member(body: MemberIn):
    members = list(kv_get("team", DEFAULT_TEAM))
    if any(x["name"].lower() == body.name.strip().lower() for x in members):
        raise HTTPException(status_code=400, detail="Member already exists")
    members.append({"name": body.name.strip(), "role": body.role})
    kv_set("team", members)
    return {"ok": True}


@app.delete("/team/{name}")
def remove_member(name: str):
    members = [x for x in kv_get("team", DEFAULT_TEAM) if x["name"] != name or x["role"] == "Owner"]
    kv_set("team", members)
    return {"ok": True}


@app.post("/admin/demo")
def load_demo():
    samples = [
        ("Sarah J.", [("user", "Where is my order ORD-1001?"), ("bot", "Order ORD-1001 is **shipped** with Express Courier. Tracking: TRK-884920.")], False),
        ("Michael B.", [("user", "Do you offer refunds for damaged items?"), ("bot", "Yes. Refunds are processed within 3-5 business days after the returned item passes inspection.")], False),
        ("Richard B.", [("user", "My parcel arrived broken and I want to talk to someone"), ("bot", "A human agent will review your case. Your ticket number is **TKT-DEMO**.")], True),
        ("Anonymous Visitor", [("user", "Is cash on delivery available?"), ("bot", "Yes, Cash on Delivery (COD) is available on all shipping areas.")], False),
    ]
    for name, msgs, esc_flag in samples:
        sid = "demo-" + secrets.token_hex(3)
        c = get_or_create_conv(sid, name)
        c["demo"], c["escalated"] = True, esc_flag
        c["mode"] = "human" if esc_flag else "ai"
        for role, text in msgs:
            add_msg(c, role, text, {"intent": "demo"} if role == "bot" else {})
        conv_save(c)
    return {"ok": True}


@app.post("/admin/reset")
def reset_demo():
    store = get_local_data()
    for k in ("conversations", "feedback"):
        store[k] = {} if k == "conversations" else []
    store["tickets"], store["support_logs"] = [], []
    _persist()
    if supabase is not None:
        for table, col in (("conversations", "id"), ("support_logs", "query")):
            try:
                supabase.table(table).delete().neq(col, "__none__").execute()
            except Exception:
                pass
    return {"ok": True}
