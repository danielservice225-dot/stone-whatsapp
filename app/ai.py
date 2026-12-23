import httpx
from .config import settings
from .knowledge import retrieve


def _extract_answer(data) -> str:
    """Accept common response envelopes from custom and OpenAI-compatible model APIs."""
    if isinstance(data, str):
        return data.strip()
    if isinstance(data, list):
        for item in data:
            answer = _extract_answer(item)
            if answer:
                return answer
    if isinstance(data, dict):
        for key in (
            "response", "answer", "reply", "text", "output", "message",
            "generated_text", "content", "completion", "result", "data",
        ):
            value = data.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
            if isinstance(value, (dict, list)):
                nested = _extract_answer(value)
                if nested:
                    return nested
        choices = data.get("choices")
        if isinstance(choices, list):
            for choice in choices:
                if not isinstance(choice, dict):
                    continue
                message = choice.get("message")
                if isinstance(message, dict):
                    content = message.get("content")
                    if isinstance(content, str) and content.strip():
                        return content.strip()
                answer = _extract_answer(choice.get("text", ""))
                if answer:
                    return answer
    return ""


def generate_reply(user_text: str, messages: list[dict]) -> str:
    if not settings.ai_api_url or not settings.ai_api_key:
        raise RuntimeError("AI_API_URL ou AI_API_KEY manquant dans Render.")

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
    base_url = settings.ai_api_url.rstrip("/")
    url = base_url if base_url.endswith("/chat") else base_url + "/chat"

    try:
        with httpx.Client(timeout=settings.ai_timeout_seconds, follow_redirects=True) as client:
            response = client.post(url, json=payload, headers=headers)
            response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        raise RuntimeError(f"L'API IA a répondu HTTP {status}. Vérifie la clé et le contrat de l'API.") from exc
    except httpx.TimeoutException as exc:
        raise RuntimeError("Délai dépassé lors de l'appel au serveur IA.") from exc
    except httpx.RequestError as exc:
        raise RuntimeError(f"Serveur IA inaccessible : {type(exc).__name__}. Vérifie l'URL du tunnel Cloudflare.") from exc

    try:
        data = response.json()
    except ValueError:
        data = response.text

    answer = _extract_answer(data)
    if not answer:
        content_type = response.headers.get("content-type", "inconnu")
        raise ValueError(f"Réponse IA sans texte exploitable (HTTP {response.status_code}, {content_type}).")
    return answer
