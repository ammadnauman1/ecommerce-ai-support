import os
import re
from pathlib import Path
from typing import Optional

import joblib
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from supabase import create_client

from seed_data import (
    KNOWLEDGE_DOCS,
    SAMPLE_ORDERS,
    cosine_similarity,
    load_local_store,
    save_local_store,
    seed_local,
)

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = BASE_DIR / "artifacts"
CONFIDENCE_THRESHOLD = float(os.environ.get("CONFIDENCE_THRESHOLD", "0.50"))
CHAT_MODEL = os.environ.get("GEMINI_CHAT_MODEL", "gemini-2.5-flash")
EMBED_MODEL = os.environ.get("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")

app = FastAPI(title="Ecommerce AI Support API", version="1.0.0")

# Load ML artifacts
best_model = joblib.load(ARTIFACTS_DIR / "best_intent_model.joblib")
vectorizer = joblib.load(ARTIFACTS_DIR / "tfidf_vectorizer.joblib")
label_encoder = joblib.load(ARTIFACTS_DIR / "label_encoder.joblib")

# Initialize Supabase & Gemini
supabase_url = os.environ.get("SUPABASE_URL", "").strip()
supabase_key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()
supabase = create_client(supabase_url, supabase_key) if (supabase_url and supabase_key) else None
gemini_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

_LOCAL_CACHE: Optional[dict] = None


def get_local_data() -> dict:
    global _LOCAL_CACHE
    if _LOCAL_CACHE is not None:
        return _LOCAL_CACHE
    store = load_local_store()
    if not store.get("orders"):
        store["orders"] = list(SAMPLE_ORDERS)
    if not store.get("knowledge_base"):
        try:
            store = seed_local()
        except Exception:
            store["knowledge_base"] = [
                {**doc, "embedding": []} for doc in KNOWLEDGE_DOCS
            ]
    store.setdefault("support_logs", [])
    _LOCAL_CACHE = store
    return _LOCAL_CACHE


class SupportRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Customer support message")
    order_number: Optional[str] = Field(default=None, description="Optional order ID like ORD-1001")


class SupportResponse(BaseModel):
    predicted_intent: str
    confidence: float
    routed_action: str
    order_data: Optional[dict] = None
    retrieved_docs: list[dict] = []
    answer: str
    storage_backend: str = "supabase"


def extract_order_number(text: str, explicit_order: Optional[str]) -> Optional[str]:
    if explicit_order and explicit_order.strip():
        return explicit_order.strip().upper()
    match = re.search(r"\b(ORD-\d+)\b", text.upper())
    return match.group(1) if match else None


def classify_intent(query: str) -> tuple[str, float]:
    X = vectorizer.transform([query])
    if hasattr(best_model, "predict_proba"):
        probs = best_model.predict_proba(X)[0]
        idx = int(probs.argmax())
        confidence = float(probs[idx])
    else:
        pred = best_model.predict(X)
        idx = int(pred[0]) if hasattr(pred[0], "__int__") else int(label_encoder.transform(pred)[0])
        confidence = 1.0
    intent = str(label_encoder.inverse_transform([idx])[0])
    return intent, confidence


def embed_query(text: str) -> list[float]:
    res = gemini_client.models.embed_content(
        model=EMBED_MODEL,
        contents=text,
        config=types.EmbedContentConfig(output_dimensionality=768),
    )
    return list(res.embeddings[0].values)


def retrieve_docs_local(query: str, intent: str) -> list[dict]:
    store = get_local_data()
    kb = store.get("knowledge_base") or []
    if not kb:
        return []

    q_emb = None
    try:
        q_emb = embed_query(query)
    except Exception:
        q_emb = None

    scored = []
    q_words = set(re.findall(r"\w+", query.lower()))
    for doc in kb:
        emb = doc.get("embedding") or []
        if q_emb and emb:
            sim = cosine_similarity(q_emb, emb)
        else:
            text_words = set(re.findall(r"\w+", f"{doc.get('title', '')} {doc.get('content', '')}".lower()))
            sim = len(q_words & text_words) / max(1, len(q_words))

        doc_intent = doc.get("intent_category")
        if intent and doc_intent == intent:
            sim += 0.08
        scored.append((sim, doc))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_docs = []
    for sim, doc in scored[:4]:
        item = {k: v for k, v in doc.items() if k != "embedding"}
        item["similarity"] = round(float(sim), 4)
        top_docs.append(item)
    return top_docs


def retrieve_docs(query: str, intent: str) -> tuple[list[dict], str]:
    if supabase is not None:
        try:
            q_emb = embed_query(query)
            rpc_res = supabase.rpc(
                "match_support_docs",
                {
                    "query_embedding": q_emb,
                    "match_threshold": 0.30,
                    "match_count": 4,
                    "filter_intent": intent,
                },
            ).execute()
            docs = rpc_res.data or []
            if not docs:
                fallback_res = supabase.rpc(
                    "match_support_docs",
                    {
                        "query_embedding": q_emb,
                        "match_threshold": 0.25,
                        "match_count": 3,
                        "filter_intent": None,
                    },
                ).execute()
                docs = fallback_res.data or []
            return docs, "supabase"
        except Exception:
            pass
    return retrieve_docs_local(query, intent), "local_fallback"


def lookup_order(order_number: Optional[str]) -> Optional[dict]:
    if not order_number:
        return None
    if supabase is not None:
        try:
            res = (
                supabase.table("orders")
                .select("*")
                .eq("order_number", order_number)
                .limit(1)
                .execute()
            )
            if res.data:
                return res.data[0]
        except Exception:
            pass

    store = get_local_data()
    for order in store.get("orders", []):
        if str(order.get("order_number", "")).upper() == order_number.upper():
            return order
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


def generate_answer(
    query: str,
    intent: str,
    confidence: float,
    routed_action: str,
    order_data: Optional[dict],
    docs: list[dict],
) -> str:
    kb_context = "\n\n".join(
        [f"[{d.get('title')}]: {d.get('content')}" for d in docs]
    ) or "No specific policy document matched."

    order_context = str(order_data) if order_data else "No order record attached."

    prompt = f"""
You are a helpful, accurate ecommerce customer support assistant.
Answer the customer's query using ONLY the provided knowledge base context and order record.
If exact order details or policy info are missing, state clearly what is missing and guide the customer on what to provide (such as their order number) or offer human support escalation.

Detected Intent: {intent} (confidence: {confidence:.2%})
Routing Action: {routed_action}

Order Record:
{order_context}

Knowledge Base Context:
{kb_context}

Customer Query:
{query}
""".strip()

    response = gemini_client.models.generate_content(
        model=CHAT_MODEL,
        contents=prompt,
    )
    return response.text or "I could not generate a response right now. Please try again."


@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <!doctype html>
    <html>
    <head>
      <meta charset="utf-8" />
      <title>Ecommerce AI Support</title>
      <style>
        body { font-family: Arial, sans-serif; max-width: 720px; margin: 40px auto; padding: 0 16px; }
        input, textarea, button { width: 100%; padding: 10px; margin-top: 8px; box-sizing: border-box; }
        button { background: #111827; color: #fff; border: 0; cursor: pointer; font-weight: bold; }
        pre { background: #f3f4f6; padding: 14px; white-space: pre-wrap; border-radius: 6px; }
      </style>
    </head>
    <body>
      <h2>Ecommerce AI Support Assistant</h2>
      <p>Try queries like: <code>Where is my order ORD-1001?</code> or <code>What is your return policy?</code></p>
      <label>Order Number (optional):
        <input id="order_number" placeholder="ORD-1001" />
      </label>
      <label>Customer Query:
        <textarea id="query" rows="3" placeholder="Where is my order ORD-1001?"></textarea>
      </label>
      <button onclick="sendQuery()">Ask Support</button>
      <h3>Response</h3>
      <pre id="out">Waiting for query...</pre>
      <script>
        async function sendQuery() {
          const query = document.getElementById("query").value.trim();
          const order_number = document.getElementById("order_number").value.trim() || null;
          const out = document.getElementById("out");
          if (!query) { out.textContent = "Please enter a query."; return; }
          out.textContent = "Loading...";
          const res = await fetch("/support/query", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query, order_number })
          });
          const data = await res.json();
          out.textContent = JSON.stringify(data, null, 2);
        }
      </script>
    </body>
    </html>
    """


@app.get("/health")
def health():
    return {"status": "ok", "confidence_threshold": CONFIDENCE_THRESHOLD}


@app.post("/support/query", response_model=SupportResponse)
def handle_support_query(payload: SupportRequest):
    try:
        intent, confidence = classify_intent(payload.query)
        order_num = extract_order_number(payload.query, payload.order_number)
        order_data = lookup_order(order_num)

        if confidence < CONFIDENCE_THRESHOLD:
            routed_action = "clarify_or_escalate"
        elif order_data:
            routed_action = f"order_lookup:{intent}"
        else:
            routed_action = f"rag_policy:{intent}"

        docs, backend = retrieve_docs(payload.query, intent)
        answer = generate_answer(
            query=payload.query,
            intent=intent,
            confidence=confidence,
            routed_action=routed_action,
            order_data=order_data,
            docs=docs,
        )

        save_support_log(
            {
                "query": payload.query,
                "predicted_intent": intent,
                "confidence": round(confidence, 4),
                "routed_action": routed_action,
                "retrieved_doc_ids": [d["id"] for d in docs if "id" in d],
                "answer": answer,
            }
        )

        return SupportResponse(
            predicted_intent=intent,
            confidence=round(confidence, 4),
            routed_action=routed_action,
            order_data=order_data,
            retrieved_docs=docs,
            answer=answer,
            storage_backend=backend,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))