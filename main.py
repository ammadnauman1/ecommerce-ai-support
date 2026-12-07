import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

try:
    from google import genai
except Exception:
    genai = None

try:
    import seed_data as user_seed_data
except Exception:
    user_seed_data = None


BASE_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = BASE_DIR / "artifacts"

CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.50"))
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_CHAT_MODEL = os.getenv("GEMINI_CHAT_MODEL", "gemini-3.5-flash-lite").strip()


DEFAULT_ORDERS: Dict[str, Dict[str, Any]] = {
    "ORD-1001": {
        "order_id": "ORD-1001",
        "customer_name": "Ayesha Tariq",
        "email": "ayesha.tariq@example.com",
        "items": ["2-in-1 Matte Lip & Liner Set (Velvet Rose)", "Hydrating Lip Gloss"],
        "total_amount": "PKR 2,450",
        "payment_method": "Cash on Delivery",
        "status": "In Transit",
        "courier": "Leopards Courier",
        "tracking_number": "LP-88492014",
        "estimated_delivery": "Within 2 business days",
        "shipping_city": "Lahore",
    },
    "ORD-1002": {
        "order_id": "ORD-1002",
        "customer_name": "Bilal Ahmed",
        "email": "bilal.ahmed@example.com",
        "items": ["Smart Line-Following Robot Car Kit", "L298N Motor Driver Module"],
        "total_amount": "PKR 6,800",
        "payment_method": "Bank Transfer",
        "status": "Delivered",
        "courier": "TCS Express",
        "tracking_number": "TCS-55109283",
        "estimated_delivery": "Delivered yesterday",
        "shipping_city": "Islamabad",
    },
    "ORD-1003": {
        "order_id": "ORD-1003",
        "customer_name": "Zainab Mahmood",
        "email": "zainab.m@example.com",
        "items": ["Productivity Notion OS Bundle", "Creator Content Planner"],
        "total_amount": "PKR 1,990",
        "payment_method": "Online Paid",
        "status": "Processing",
        "courier": "Instant Digital + Email Dispatch",
        "tracking_number": "DIG-302918",
        "estimated_delivery": "Within 24 hours",
        "shipping_city": "Karachi",
    },
    "ORD-1004": {
        "order_id": "ORD-1004",
        "customer_name": "Hamza Raza",
        "email": "hamza.raza@example.com",
        "items": ["Arduino Uno R3 Sensor Starter Pack"],
        "total_amount": "PKR 4,350",
        "payment_method": "Cash on Delivery",
        "status": "Packed & Ready for Dispatch",
        "courier": "Leopards Courier",
        "tracking_number": "LP-99201455",
        "estimated_delivery": "2 to 4 business days",
        "shipping_city": "Faisalabad",
    },
}

DEFAULT_POLICIES: List[Dict[str, str]] = [
    {
        "topic": "order_tracking",
        "title": "Order Tracking & Delivery Timeline",
        "content": (
            "Standard orders are processed within 24 hours and delivered in 2 to 4 business days "
            "across major cities (3 to 5 business days in remote areas). Once dispatched, a tracking "
            "number is shared so customers can follow their parcel."
        ),
    },
    {
        "topic": "return_refund",
        "title": "Return, Exchange & Refund Policy",
        "content": (
            "Customers can request an exchange or return within 7 days of delivery for damaged, "
            "defective, or incorrect items. Physical items must be unused and in original packaging; "
            "refunds or replacements are processed within 3 to 5 business days after inspection."
        ),
    },
    {
        "topic": "payment_shipping",
        "title": "Payment Methods & Shipping Charges",
        "content": (
            "We support Cash on Delivery (COD), bank transfers, and online payments. Orders above "
            "PKR 3,000 qualify for free standard shipping; orders below that carry a flat PKR 250 delivery fee."
        ),
    },
    {
        "topic": "cancellation",
        "title": "Order Cancellation & Address Change",
        "content": (
            "Orders can be cancelled or have their delivery address updated free of charge before they "
            "are handed over to the courier. Once shipped, our support team assists with re-routing or return."
        ),
    },
]


def load_orders_store() -> Dict[str, Dict[str, Any]]:
    orders = {k: dict(v) for k, v in DEFAULT_ORDERS.items()}
    if user_seed_data is None:
        return orders

    for attr in ("ORDERS", "SAMPLE_ORDERS", "orders", "sample_orders"):
        raw = getattr(user_seed_data, attr, None)
        if isinstance(raw, dict):
            for k, v in raw.items():
                if isinstance(v, dict):
                    oid = str(v.get("order_id") or v.get("id") or k).upper()
                    orders[oid] = {"order_id": oid, **v}
        elif isinstance(raw, list):
            for item in raw:
                if isinstance(item, dict):
                    oid = str(item.get("order_id") or item.get("id") or "").upper()
                    if oid:
                        orders[oid] = {"order_id": oid, **item}
    return orders


def load_policies_store() -> List[Dict[str, str]]:
    policies = list(DEFAULT_POLICIES)
    if user_seed_data is None:
        return policies

    for attr in ("POLICIES", "KB_DOCS", "FAQS", "KNOWLEDGE_BASE", "policies", "faqs"):
        raw = getattr(user_seed_data, attr, None)
        if isinstance(raw, list):
            for entry in raw:
                if isinstance(entry, dict):
                    title = str(entry.get("title") or entry.get("question") or entry.get("topic") or "Store Policy")
                    content = str(entry.get("content") or entry.get("answer") or entry.get("text") or "")
                    if content:
                        policies.append({
                            "topic": str(entry.get("topic") or "policy"),
                            "title": title,
                            "content": content,
                        })
                elif isinstance(entry, str) and entry.strip():
                    policies.append({"topic": "policy", "title": "Store Info", "content": entry.strip()})
    return policies


class MLIntentEngine:
    def __init__(self, artifacts_dir: Path) -> None:
        self.model = None
        self.vectorizer = None
        self.label_encoder = None
        self.metadata: Dict[str, Any] = {}
        self.loaded = False
        self._load_artifacts(artifacts_dir)

    def _load_artifacts(self, directory: Path) -> None:
        meta_path = directory / "model_metadata.json"
        if meta_path.exists():
            try:
                self.metadata = json.loads(meta_path.read_text(encoding="utf-8"))
            except Exception:
                self.metadata = {}

        model_candidates = [
            directory / "best_intent_model.joblib",
            directory / "intent_model.joblib",
        ]
        vec_candidates = [
            directory / "tfidf_vectorizer.joblib",
            directory / "vectorizer.joblib",
        ]
        enc_candidates = [
            directory / "label_encoder.joblib",
        ]

        model_path = next((p for p in model_candidates if p.exists()), None)
        vec_path = next((p for p in vec_candidates if p.exists()), None)
        enc_path = next((p for p in enc_candidates if p.exists()), None)

        try:
            if model_path:
                self.model = joblib.load(model_path)
            if vec_path:
                self.vectorizer = joblib.load(vec_path)
            if enc_path:
                self.label_encoder = joblib.load(enc_path)
            self.loaded = self.model is not None
        except Exception:
            self.loaded = False

    def predict(self, text: str, has_order: bool) -> Dict[str, Any]:
        cleaned = (text or "").strip()
        if self.loaded and self.model is not None and cleaned:
            try:
                features = self.vectorizer.transform([cleaned]) if self.vectorizer is not None else [cleaned]
                proba = None
                if hasattr(self.model, "predict_proba"):
                    probs = self.model.predict_proba(features)[0]
                    best_idx = int(probs.argmax())
                    confidence = float(probs[best_idx])
                    raw_label = self.model.classes_[best_idx]
                else:
                    raw_label = self.model.predict(features)[0]
                    confidence = 0.82

                if self.label_encoder is not None:
                    try:
                        intent_name = str(self.label_encoder.inverse_transform([raw_label])[0])
                    except Exception:
                        intent_name = str(raw_label)
                else:
                    intent_name = str(raw_label)

                if has_order and any(w in cleaned.lower() for w in ["order", "status", "track", "where", "ship", "deliver"]):
                    intent_name = "order_status"
                    confidence = max(confidence, 0.91)

                return {
                    "intent": intent_name,
                    "confidence": round(confidence, 3),
                    "source": "trained_joblib_model",
                }
            except Exception:
                pass

        low = cleaned.lower()
        if has_order or any(k in low for k in ["ord-", "order", "track", "where is my", "status", "deliver", "time"]):
            return {"intent": "order_status", "confidence": 0.90, "source": "rule_fallback"}
        if any(k in low for k in ["return", "refund", "exchange", "replace", "damaged"]):
            return {"intent": "return_refund", "confidence": 0.88, "source": "rule_fallback"}
        if any(k in low for k in ["payment", "cod", "cash on delivery", "shipping fee", "price", "cost"]):
            return {"intent": "payment_shipping", "confidence": 0.85, "source": "rule_fallback"}
        if any(k in low for k in ["cancel", "address", "change"]):
            return {"intent": "order_cancellation", "confidence": 0.84, "source": "rule_fallback"}
        return {"intent": "general_support", "confidence": 0.72, "source": "rule_fallback"}


ORDERS_DB = load_orders_store()
POLICIES_DB = load_policies_store()
INTENT_ENGINE = MLIntentEngine(ARTIFACTS_DIR)

app = FastAPI(title="Ecommerce AI Support Assistant", version="2.0.0")


class SupportQueryRequest(BaseModel):
    query: str
    order_id: Optional[str] = None


def extract_order_id(query: str, explicit_order_id: Optional[str]) -> Optional[str]:
    if explicit_order_id and explicit_order_id.strip():
        candidate = explicit_order_id.strip().upper()
        if candidate in ORDERS_DB:
            return candidate
        if candidate.isdigit() and f"ORD-{candidate}" in ORDERS_DB:
            return f"ORD-{candidate}"
        return candidate

    match = re.search(r"\bORD-\d+\b", (query or "").upper())
    if match:
        return match.group(0)
    return None


def retrieve_relevant_policies(query: str, intent: str) -> List[Dict[str, str]]:
    low = (query or "").lower()
    scored: List[tuple[int, Dict[str, str]]] = []
    for pol in POLICIES_DB:
        score = 0
        topic = pol.get("topic", "").lower()
        if intent and intent in topic:
            score += 3
        for word in re.findall(r"[a-z]{3,}", low):
            if word in pol["title"].lower() or word in pol["content"].lower():
                score += 1
        scored.append((score, pol))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = [p for s, p in scored if s > 0][:2]
    return top if top else POLICIES_DB[:1]


def build_grounded_fallback_answer(
    query: str,
    intent: str,
    order: Optional[Dict[str, Any]],
    policies: List[Dict[str, str]],
) -> str:
    parts: List[str] = []
    if order:
        items_str = ", ".join(order.get("items", [])) if isinstance(order.get("items"), list) else str(order.get("items", ""))
        parts.append(
            f"Order **{order['order_id']}** ({order.get('customer_name', 'Customer')}) is currently "
            f"**{order.get('status', 'Active')}** via **{order.get('courier', 'Courier')}** "
            f"(Tracking: `{order.get('tracking_number', 'N/A')}`). "
            f"Items: {items_str} | Total: {order.get('total_amount', 'N/A')} | "
            f"Estimated Delivery: {order.get('estimated_delivery', '2-4 business days')}."
        )
    elif any(tok in (query or "").upper() for tok in ["ORD-"]):
        available = ", ".join(sorted(ORDERS_DB.keys()))
        parts.append(
            f"That specific order ID wasn't found in the demo store. Try one of the sample orders: {available}."
        )

    if policies and (not order or intent != "order_status"):
        for p in policies[:1]:
            parts.append(f"**{p['title']}:** {p['content']}")

    if not parts:
        sample_list = ", ".join(sorted(ORDERS_DB.keys()))
        parts.append(
            f"I can help check sample orders ({sample_list}) or answer questions about delivery times, "
            f"returns, refunds, and payments."
        )

    return "\n\n".join(parts)


def generate_support_reply(
    query: str,
    intent: str,
    confidence: float,
    order: Optional[Dict[str, Any]],
    policies: List[Dict[str, str]],
) -> tuple[str, str]:
    fallback_text = build_grounded_fallback_answer(query, intent, order, policies)
    if not GEMINI_API_KEY or genai is None:
        return fallback_text, "local_knowledge_engine"

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        context_payload = {
            "customer_query": query,
            "detected_intent": intent,
            "intent_confidence": confidence,
            "order_record": order,
            "relevant_policies": policies,
            "available_demo_orders": list(ORDERS_DB.keys()),
        }
        prompt = (
            "You are a helpful, concise ecommerce customer support assistant. "
            "Answer using ONLY the provided order_record and relevant_policies. "
            "If an order_record is present, clearly mention its status, tracking number, items, and delivery estimate. "
            "Keep the response clear, polite, and well-structured.\n\n"
            f"Context:\n{json.dumps(context_payload, indent=2)}"
        )
        response = client.models.generate_content(
            model=GEMINI_CHAT_MODEL,
            contents=prompt,
        )
        text = (getattr(response, "text", None) or "").strip()
        if text:
            return text, f"gemini:{GEMINI_CHAT_MODEL}"
    except Exception:
        pass

    return fallback_text, "local_knowledge_engine"


@app.get("/health")
def health_check() -> Dict[str, Any]:
    return {
        "status": "ok",
        "model_loaded": INTENT_ENGINE.loaded,
        "model_source": "artifacts" if INTENT_ENGINE.loaded else "fallback",
        "chat_model": GEMINI_CHAT_MODEL,
        "sample_orders": sorted(ORDERS_DB.keys()),
    }


@app.get("/orders")
def list_demo_orders() -> Dict[str, Any]:
    return {"orders": list(ORDERS_DB.values())}


@app.post("/support/query")
def support_query(payload: SupportQueryRequest) -> Dict[str, Any]:
    query = (payload.query or "").strip()
    if not query:
        raise HTTPException(status_code=400, detail="Customer query cannot be empty.")

    order_id = extract_order_id(query, payload.order_id)
    order = ORDERS_DB.get(order_id) if order_id else None

    prediction = INTENT_ENGINE.predict(query, has_order=order is not None)
    intent = prediction["intent"]
    confidence = prediction["confidence"]
    needs_human_review = confidence < CONFIDENCE_THRESHOLD

    policies = retrieve_relevant_policies(query, intent)
    answer, responder = generate_support_reply(query, intent, confidence, order, policies)

    return {
        "answer": answer,
        "intent": intent,
        "confidence": confidence,
        "confidence_threshold": CONFIDENCE_THRESHOLD,
        "needs_human_review": needs_human_review,
        "intent_engine": prediction["source"],
        "responder": responder,
        "order": order,
        "matched_order_id": order_id,
        "available_sample_orders": sorted(ORDERS_DB.keys()),
    }


@app.get("/", response_class=HTMLResponse)
def home_ui() -> str:
    sample_buttons_html = "".join(
        f'<button type="button" class="chip" onclick="fillDemo(\'{oid}\', \'Where is my order {oid} and what is its delivery status?\')">{oid} Status</button>'
        for oid in sorted(ORDERS_DB.keys())
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Ecommerce AI Support Assistant</title>
  <style>
    * {{ box-sizing: border-box; font-family: Inter, system-ui, -apple-system, sans-serif; }}
    body {{ margin: 0; background: #f4f6fb; color: #111827; padding: 28px 16px; }}
    .container {{ max-width: 820px; margin: 0 auto; background: #fff; border-radius: 14px; padding: 28px; box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08); }}
    h1 {{ margin: 0 0 6px; font-size: 24px; }}
    .sub {{ margin: 0 0 18px; color: #4b5563; font-size: 14px; }}
    .chips {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; }}
    .chip {{ border: 1px solid #d1d5db; background: #f9fafb; color: #111827; padding: 6px 12px; border-radius: 999px; font-size: 12px; cursor: pointer; }}
    .chip:hover {{ background: #eef2ff; border-color: #6366f1; }}
    label {{ display: block; font-weight: 600; font-size: 13px; margin: 12px 0 6px; }}
    input, textarea {{ width: 100%; padding: 10px 12px; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 14px; }}
    textarea {{ min-height: 84px; resize: vertical; }}
    button.primary {{ margin-top: 14px; width: 100%; padding: 12px; background: #111827; color: #fff; border: none; border-radius: 8px; font-size: 15px; font-weight: 600; cursor: pointer; }}
    button.primary:hover {{ background: #1f2937; }}
    .result-box {{ margin-top: 22px; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; padding: 18px; display: none; }}
    .meta {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }}
    .badge {{ background: #e0e7ff; color: #3730a3; padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }}
    .badge.ok {{ background: #dcfce7; color: #166534; }}
    .answer {{ white-space: pre-line; line-height: 1.6; font-size: 14px; color: #0f172a; }}
    .order-card {{ margin-top: 14px; padding: 12px; background: #fff; border: 1px solid #e5e7eb; border-radius: 8px; font-size: 13px; }}
  </style>
</head>
<body>
  <div class="container">
    <h1>Ecommerce AI Support Assistant</h1>
    <p class="sub">Demo mode with built-in sample orders (<code>ORD-1001</code> to <code>ORD-1004</code>), trained intent model, and policy retrieval.</p>

    <div class="chips">
      {sample_buttons_html}
      <button type="button" class="chip" onclick="fillDemo('', 'What is your return and refund policy?')">Return Policy</button>
      <button type="button" class="chip" onclick="fillDemo('', 'What payment methods and shipping charges apply?')">Shipping & COD</button>
    </div>

    <label for="orderId">Sample / Order Number (optional)</label>
    <input id="orderId" type="text" placeholder="e.g. ORD-1001" value="ORD-1001" />

    <label for="query">Customer Query</label>
    <textarea id="query" placeholder="Ask about a sample order or store policy...">Where is my order ORD-1001 and when will it be delivered?</textarea>

    <button id="submitBtn" class="primary" onclick="sendQuery()">Ask Support</button>

    <div id="resultBox" class="result-box">
      <div id="metaBadges" class="meta"></div>
      <div id="answerText" class="answer"></div>
      <div id="orderCard" class="order-card" style="display:none;"></div>
    </div>
  </div>

  <script>
    function fillDemo(orderVal, queryVal) {{
      document.getElementById("orderId").value = orderVal;
      document.getElementById("query").value = queryVal;
      sendQuery();
    }}

    async function sendQuery() {{
      const btn = document.getElementById("submitBtn");
      const orderId = document.getElementById("orderId").value.trim();
      const query = document.getElementById("query").value.trim();
      if (!query) return;

      btn.disabled = true;
      btn.textContent = "Processing...";

      try {{
        const res = await fetch("/support/query", {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{ order_id: orderId || null, query }})
        }});
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || "Request failed");

        const box = document.getElementById("resultBox");
        box.style.display = "block";

        document.getElementById("metaBadges").innerHTML = `
          <span class="badge ok">Intent: ${{data.intent}} (${{Math.round((data.confidence || 0) * 100)}}%)</span>
          <span class="badge">Engine: ${{data.intent_engine}}</span>
          <span class="badge">Responder: ${{data.responder}}</span>
        `;

        document.getElementById("answerText").textContent = data.answer;

        const orderCard = document.getElementById("orderCard");
        if (data.order) {{
          const items = Array.isArray(data.order.items) ? data.order.items.join(", ") : data.order.items;
          orderCard.style.display = "block";
          orderCard.innerHTML = `
            <strong>Order Details (${{data.order.order_id}})</strong><br/>
            Customer: ${{data.order.customer_name || "N/A"}} | Status: <strong>${{data.order.status || "N/A"}}</strong><br/>
            Courier: ${{data.order.courier || "N/A"}} | Tracking: <code>${{data.order.tracking_number || "N/A"}}</code><br/>
            Items: ${{items}} | Total: ${{data.order.total_amount || "N/A"}}
          `;
        }} else {{
          orderCard.style.display = "none";
        }}
      }} catch (err) {{
        const box = document.getElementById("resultBox");
        box.style.display = "block";
        document.getElementById("metaBadges").innerHTML = `<span class="badge">Notice</span>`;
        document.getElementById("answerText").textContent = err.message;
        document.getElementById("orderCard").style.display = "none";
      }} finally {{
        btn.disabled = false;
        btn.textContent = "Ask Support";
      }}
    }}
  </script>
</body>
</html>
"""
