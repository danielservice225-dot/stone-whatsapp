import httpx
from .config import settings
from .knowledge import retrieve


def _extract_answer(data) -> str:
    if isinstance(data, str):
        return data.strip()
    if isinstance(data, dict):
        for key in ("response", "answer", "reply", "text", "output", "message"):
            value = data.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
            if isinstance(value, dict):
                nested = _extract_answer(value)
                if nested:
                    return nested
    return ""


def generate_reply(user_text: str, messages: list[dict]) -> str:
    if not settings.ai_api_url or not settings.ai_api_key:
        return "Le service IA STONE n'est pas encore configuré. Vérifie AI_API_URL et AI_API_KEY dans les variables d'environnement."

    context = retrieve(user_text)
    prompt_parts = [settings.bot_system_prompt]
    if context:
        prompt_parts.append("Informations de référence (à utiliser si pertinentes) :\n" + context)

    recent = messages[-12:]
    transcript = []
    for item in recent:
        role = "STONE" if item.get("role") == "assistant" else "Utilisateur"
        content = str(item.get("content", "")).strip()
        if content:
            transcript.append(f"{role}: {content}")
    if transcript:
        prompt_parts.append("Historique récent de la conversation :\n" + "\n".join(transcript))

    prompt_parts.append("Nouveau message WhatsApp :\n" + user_text)
    message = "\n\n".join(prompt_parts)

    payload = {
        "message": message,
        "task": settings.ai_task,
        "lang": settings.ai_lang,
        "max_new_tokens": settings.ai_max_new_tokens,
    }
    headers = {
        "Authorization": f"Bearer {settings.ai_api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    url = settings.ai_api_url.rstrip("/") + "/chat"

    with httpx.Client(timeout=settings.ai_timeout_seconds) as client:
        response = client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        try:
            data = response.json()
        except ValueError:
            data = response.text

    answer = _extract_answer(data)
    if not answer:
        raise ValueError("La réponse de l'API STONE AI ne contient aucun texte exploitable.")
    return answer
