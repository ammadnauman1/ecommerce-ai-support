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
    seen = {o["order_number"] for o in orders}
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
    except Exception:
        pass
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
    return {"status": "ok", "confidence_threshold": CONFIDENCE_THRESHOLD}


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


HOME_HTML = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ecommerce AI Support</title>
<style>
*{box-sizing:border-box}body{font-family:Inter,Arial,sans-serif;background:#0f1020;color:#e8e8f5;margin:0;padding:24px}
.wrap{max-width:1100px;margin:auto;display:grid;grid-template-columns:1.3fr 1fr;gap:20px}
@media(max-width:850px){.wrap{grid-template-columns:1fr}}
.card{background:#1a1b30;border:1px solid #2c2e4d;border-radius:14px;padding:18px}
h2{margin:0 0 4px}h3{margin:0 0 12px}.sub{color:#9a9cc0;font-size:14px;margin-bottom:12px}
#chat{height:380px;overflow-y:auto;display:flex;flex-direction:column;gap:10px;padding:6px 2px}
.msg{max-width:85%;padding:10px 14px;border-radius:14px;font-size:14px;line-height:1.5;white-space:pre-wrap}
.me{align-self:flex-end;background:#7c4dff}.bot{align-self:flex-start;background:#26284a}
.tags{font-size:11px;color:#a9abd6;margin-top:6px}
.row{display:flex;gap:8px;margin-top:10px}input,select{width:100%;padding:10px;margin-top:8px;border-radius:8px;border:1px solid #34365c;background:#12132a;color:#fff}
button{background:#7c4dff;color:#fff;border:0;border-radius:8px;padding:10px 16px;cursor:pointer;font-weight:bold}
button.sec{background:#26284a}.chips{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}
.chips button{background:#26284a;font-weight:normal;font-size:12px;padding:6px 10px;border-radius:20px}
.ok{background:#12351f;border:1px solid #1f6b3a;border-radius:8px;padding:10px;margin-top:10px;font-size:14px}
table{width:100%;font-size:13px;border-collapse:collapse;margin-top:6px}td,th{padding:6px;border-bottom:1px solid #2c2e4d;text-align:left}
</style></head><body><div class="wrap">
<div class="card"><h2>Ecommerce AI Support</h2><div class="sub">Ask about orders, shipping, returns, refunds, payments.</div>
<div class="chips">
<button onclick="ask('Where is my order ORD-1001?')">ORD-1001 Status</button>
<button onclick="ask('What is your return policy?')">Return Policy</button>
<button onclick="ask('How long does shipping take? Is COD available?')">Shipping &amp; COD</button>
<button onclick="ask('How can I cancel my order?')">Cancel Order</button></div>
<div id="chat"><div class="msg bot">Hi! How can I help you today?</div></div>
<div class="row"><input id="q" placeholder="Type your message..." onkeydown="if(event.key==='Enter')send()"><button onclick="send()">Send</button></div></div>
<div class="card"><h3>Place Test Order</h3><div class="sub">Creates a real order. Then ask the chat for its status.</div>
<input id="n" placeholder="Name"><input id="p" placeholder="Phone"><input id="a" placeholder="Address">
<select id="prod"></select><input id="qty" type="number" min="1" value="1">
<div class="row"><button onclick="order()">Place Order (COD)</button></div><div id="res"></div>
<h3 style="margin-top:18px">Recent Orders</h3><div id="list"></div></div></div>
<script>
const $=id=>document.getElementById(id);
function esc(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;')}
function md(s){return esc(s).replace(/\\*\\*(.+?)\\*\\*/g,'<b>$1</b>')}
function add(cls,html){const d=document.createElement('div');d.className='msg '+cls;d.innerHTML=html;$('chat').appendChild(d);$('chat').scrollTop=1e9;return d}
function ask(t){$('q').value=t;send()}
async function send(){const t=$('q').value.trim();if(!t)return;$('q').value='';add('me',esc(t));const w=add('bot','...');
try{const r=await fetch('/support/query',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query:t})});
const d=await r.json();if(!r.ok)throw new Error(d.detail);
w.innerHTML=md(d.answer)+'<div class="tags">Intent: '+d.predicted_intent+' ('+Math.round(d.confidence*100)+'%) | '+d.routed_action+'</div>'}
catch(e){w.textContent='Error: '+e.message}}
async function loadProducts(){const r=await fetch('/products');(await r.json()).forEach(p=>{const o=document.createElement('option');o.value=p.name;o.textContent=p.name+' - PKR '+p.price;$('prod').appendChild(o)})}
async function loadOrders(){const r=await fetch('/orders');const o=await r.json();
$('list').innerHTML='<table><tr><th>No.</th><th>Status</th><th>Total</th></tr>'+o.map(x=>'<tr><td>'+x.order_number+'</td><td>'+x.status+'</td><td>'+x.total_amount+'</td></tr>').join('')+'</table>'}
async function order(){const b={customer_name:$('n').value,phone:$('p').value,address:$('a').value,product:$('prod').value,quantity:+$('qty').value||1};
const r=await fetch('/orders',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});const d=await r.json();
if(!r.ok){$('res').innerHTML='<div class="ok" style="background:#3a1515;border-color:#7a2a2a">Please fill all fields.</div>';return}
$('res').innerHTML='<div class="ok">Order placed: <b>'+d.order_number+'</b> (PKR '+d.total_amount+'). Now ask chat: "Status of '+d.order_number+'?"</div>';loadOrders()}
loadProducts();loadOrders();
</script></body></html>
"""
