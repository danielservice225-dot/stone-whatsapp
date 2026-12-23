import hmac
import logging
from fastapi import FastAPI, Header, HTTPException, Request
from .config import settings
from .storage import add_message, history, mark_seen, seen
from .ai import generate_reply
from .evolution import send_text

logging.basicConfig(level=settings.log_level.upper())
logger = logging.getLogger("stone-whatsapp")
app = FastAPI(title="Stone Personal AI", version="1.4.0")


@app.get("/")
async def root():
    return {"service": settings.bot_name, "status": "online", "mode": "personal_assistant"}


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "evolution_configured": bool(settings.evolution_api_url and settings.evolution_api_key and settings.evolution_instance),
        "ai_configured": bool(settings.ai_api_url and settings.ai_api_key),
        "ai_provider": "custom_stone_ai_api",
        "ai_endpoint": settings.ai_api_url.rstrip("/") if settings.ai_api_url else None,
        "owner_configured": bool(settings.owner_number_digits),
        "webhook_paths": ["/webhook", "/webhook/evolution"],
    }


def extract_message(payload: dict):
    data = payload.get("data") or {}
    key = data.get("key") or {}
    if key.get("fromMe") is True:
        return None
    message = data.get("message") or {}
    text = (
        message.get("conversation")
        or (message.get("extendedTextMessage") or {}).get("text")
        or ((message.get("imageMessage") or {}).get("caption"))
        or ((message.get("videoMessage") or {}).get("caption"))
        or ((message.get("documentMessage") or {}).get("caption"))
    )
    remote = key.get("remoteJid") or data.get("remoteJid")
    message_id = key.get("id") or data.get("id")
    if not text or not remote or remote.endswith("@g.us") or remote == "status@broadcast":
        return None
    number = remote.split("@", 1)[0].split(":", 1)[0]
    return number, str(text).strip(), str(message_id or "")


@app.post("/webhook")
@app.post("/webhook/evolution")
async def evolution_webhook(request: Request, x_webhook_secret: str | None = Header(default=None)):
    if settings.evolution_webhook_secret:
        supplied = x_webhook_secret or request.query_params.get("secret", "")
        if not hmac.compare_digest(supplied, settings.evolution_webhook_secret):
            raise HTTPException(status_code=401, detail="Invalid webhook secret")
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    event = str(payload.get("event", "")).strip().lower().replace("_", ".")
    if event and event != "messages.upsert":
        logger.info("Evolution event ignored: %s", event)
        return {"received": True, "ignored": True, "event": event}

    extracted = extract_message(payload)
    if not extracted:
        return {"received": True, "ignored": True}
    number, message_text, message_id = extracted

    owner = settings.owner_number_digits
    sender = "".join(ch for ch in number if ch.isdigit())
    if not owner or not hmac.compare_digest(sender, owner):
        logger.info("Ignored message from non-owner sender")
        return {"received": True, "ignored": True, "reason": "non_owner"}

    if message_id and seen(message_id):
        return {"received": True, "duplicate": True}
    if message_id:
        mark_seen(message_id)

    chat_id = owner
    add_message(chat_id, "user", message_text)
    try:
        reply = generate_reply(message_text, history(chat_id))
    except Exception:
        logger.exception("STONE custom AI API generation failed")
        reply = "Je rencontre un problème de connexion avec mon IA STONE. Vérifie que le serveur IA et son tunnel sont actifs, puis réessaie."
    add_message(chat_id, "assistant", reply)
    try:
        await send_text(number, reply)
    except Exception:
        logger.exception("Evolution API send failed")
        return {"received": True, "sent": False, "stage": "evolution_send"}
    return {"received": True, "sent": True}
