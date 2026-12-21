import httpx
from .config import settings
from .knowledge import retrieve


def generate_reply(user_text: str, messages: list[dict]) -> str:
    if not settings.ollama_api_key:
        return "Le service IA Ollama n'est pas encore configuré. L'administrateur doit ajouter OLLAMA_API_KEY dans Render."

    context = retrieve(user_text)
    instructions = settings.bot_system_prompt
    if context:
        instructions += "\n\nInformations de référence (à utiliser si pertinentes) :\n" + context

    conversation = []
    for item in messages[-12:]:
        role = "assistant" if item["role"] == "assistant" else "user"
        conversation.append({"role": role, "content": item["content"]})

    # Ensure the current user message is present when the caller has not appended it yet.
    if not conversation or conversation[-1]["role"] != "user" or conversation[-1]["content"] != user_text:
        conversation.append({"role": "user", "content": user_text})

    response = httpx.post(
        f"{settings.ollama_base_url.rstrip('/')}/api/chat",
        headers={
            "Authorization": f"Bearer {settings.ollama_api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": settings.ollama_model,
            "messages": [
                {"role": "system", "content": instructions},
                *conversation,
            ],
            "stream": False,
        },
        timeout=120.0,
    )
    response.raise_for_status()
    data = response.json()
    answer = (data.get("message") or {}).get("content", "").strip()
    return answer or "Je n'ai pas pu formuler une réponse. Peux-tu reformuler ?"
