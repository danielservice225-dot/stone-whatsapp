import hashlib
import hmac
import logging
from fastapi import FastAPI, Header, HTTPException, Request
from .config import settings
from .storage import add_message, history, mark_seen, seen
from .ai import generate_reply
from .evolution import send_text

logging.basicConfig(level=settings.log_level.upper())
logger = logging.getLogger("stone-whatsapp")
app = FastAPI(title="Stone WhatsApp API", version="1.0.0")

@app.get("/")
async def root():
    return {"service": settings.bot_name, "status": "online"}

@app.get("/health")
async def health():
    return {"status": "ok", "evolution_configured": bool(settings.evolution_api_url and settings.evolution_api_key and settings.evolution_instance), "ai_configured": bool(settings.gemini_api_key and settings.gemini_api_key != "replace_me")}

def extract_message(payload: dict):
    data = payload.get("data") or {}
    key = data.get("key") or {}
    if key.get("fromMe") is True:
        return None
    message = data.get("message") or {}
    text = (message.get("conversation") or
            (message.get("extendedTextMessage") or {}).get("text") or
            ((message.get("imageMessage") or {}).get("caption")) or
            ((message.get("videoMessage") or {}).get("caption")))
    remote = key.get("remoteJid") or data.get("remoteJid")
    message_id = key.get("id") or data.get("id")
    if not text or not remote or remote.endswith("@g.us") or remote == "status@broadcast":
        return None
    number = remote.split("@", 1)[0]
    return number, str(text).strip(), str(message_id or "")

@app.post("/webhook/evolution")
async def evolution_webhook(request: Request, x_webhook_secret: str | None = Header(default=None)):
    raw = await request.body()
    if settings.evolution_webhook_secret:
        supplied = x_webhook_secret or request.query_params.get("secret", "")
        if not hmac.compare_digest(supplied, settings.evolution_webhook_secret):
            raise HTTPException(status_code=401, detail="Invalid webhook secret")
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")
    event = str(payload.get("event", "")).lower()
    if event and "messages.upsert" not in event:
        return {"received": True, "ignored": True}
    extracted = extract_message(payload)
    if not extracted:
        return {"received": True, "ignored": True}
    number, text, message_id = extracted
    if message_id and seen(message_id):
        return {"received": True, "duplicate": True}
    if message_id:
        mark_seen(message_id)
    chat_id = number
    add_message(chat_id, "user", text)
    if any(keyword in text.lower() for keyword in settings.handoff_keywords):
        reply = "Je transmets votre demande à un conseiller humain. Merci de patienter."
    else:
        try:
            reply = generate_reply(text, history(chat_id))
        except Exception:
            logger.exception("AI generation failed")
            reply = "Désolé, je rencontre un problème technique. Réessaie dans quelques instants."
    add_message(chat_id, "assistant", reply)
    try:
        await send_text(number, reply)
    except Exception:
        logger.exception("Evolution API send failed")
        return {"received": True, "sent": False}
    return {"received": True, "sent": True}
