# Ecommerce Intelligent Support & Knowledge Pipeline 2.0 (Python / FastAPI)

## Folder map (plain English)
- main.py - starts the API and serves the web pages
- schema.sql - database tables (run once)
- app/connectors/ - talk to Shopify, WooCommerce, BigCommerce (products, orders)
- app/ingest.py - modules 1,3,4,5: import products, upload policies, chunk text, make embeddings
- app/retrieval.py - module 6: finds the most relevant chunks (vector + keyword), only for that store
- app/llm.py - module 7: AI answers using found chunks + tools (lookup_order, escalate_to_human)
- app/routes/ - API: chat, admin, webhooks
- public/index.html - admin dashboard (overview, inbox, orders, setup)
- public/chat.html - customer chat page (?store=STORE_ID)
- tests/ - run with: pytest

## Setup
1. Create a Postgres database with pgvector (Supabase or Neon, both free). Run schema.sql.
2. Copy .env.example to .env and fill in values. Generate ENCRYPTION_KEY: python -c "import os;print(os.urandom(32).hex())"
3. pip install -r requirements.txt
4. Run locally: uvicorn main:app --reload   then open http://localhost:8000
5. Open the dashboard, enter ADMIN_API_KEY, go to "Stores & Knowledge" and connect a store.
   Shopify creds JSON: {"access_token":"shpat_..."}   WooCommerce: {"key":"ck_..","secret":"cs_.."}   BigCommerce: {"token":".."}
6. Click "Sync products now", add a policy, then open the chat page from the Overview tab.

## Deploy
- Render / Railway (easiest, long requests OK): use the Dockerfile, add env vars.
- Vercel: works for FastAPI, but sync of big catalogs can hit time limits; use Render for heavy stores.

## Webhooks (keeps products updated automatically)
- Shopify: products/create, products/update, products/delete -> https://YOUR_HOST/api/webhooks/shopify. Store the app's client secret as webhook_secret.
- WooCommerce: product.created / product.updated / product.deleted -> https://YOUR_HOST/api/webhooks/woocommerce, same secret you type in Woo.

## Teacher demo (3 minutes)
1. Overview: show numbers come from the database.
2. In the store admin add a product, wait for webhook (or click Sync), ask the bot about it.
3. Place a test order in a Shopify dev store, ask the bot "where is order 1001? email x@y.com".
4. Change order status/fulfill it in Shopify, ask again: the answer changes (live data).
5. Refresh the page and redeploy: conversations and stats stay (Postgres).

## Before selling
- Shopify App Store needs OAuth install flow + mandatory privacy webhooks (customers/data_request, customers/redact, shop/redact); orders older than 60 days need read_all_orders scope.
- Add customer-facing auth for the dashboard (currently one admin key), privacy policy, data retention rules.
- Never log emails or tokens.
