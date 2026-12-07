import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routes import chat, admin, webhooks

app = FastAPI(title="Ecommerce AI Support")
app.include_router(chat.router)
app.include_router(admin.router)
app.include_router(webhooks.router)


@app.get("/api/health")
def health():
    return {"ok": True}


if os.path.isdir("public"):
    app.mount("/", StaticFiles(directory="public", html=True), name="public")
