import threading

import ollama
from gradio_client import Client

from .config import settings
from .knowledge import retrieve

_stone_client = None
_stone_client_lock = threading.Lock()


def _get_stone_client():
    global _stone_client
    if _stone_client is None:
        with _stone_client_lock:
            if _stone_client is None:
                _stone_client = Client(
                    settings.stone_space_id,
                    token=settings.hf_token,
                    verbose=False,
                )
    return _stone_client


def generate_reply(user_text: str, messages: list[dict]) -> str:
    context = retrieve(user_text)
    instructions = settings.bot_system_prompt
    if context:
        instructions += "\n\nInformations de référence (à utiliser si pertinentes) :\n" + context

    conversation = []
    for item in messages[-12:]:
        role = "assistant" if item["role"] == "assistant" else "user"
        conversation.append({"role": role, "content": item["content"]})

    if not conversation or conversation[-1]["role"] != "user" or conversation[-1]["content"] != user_text:
        conversation.append({"role": "user", "content": user_text})

    # Si HF_TOKEN est configuré, STONE AI est le fournisseur prioritaire.
    # Le modèle n'est jamais remplacé silencieusement par un autre modèle.
    if settings.hf_token:
        client = _get_stone_client()
        history = conversation[:-1]
        answer = client.predict(user_text, history, api_name="/chat")
        if isinstance(answer, str) and answer.strip():
            return answer.strip()
        raise RuntimeError("Le Space STONE AI n'a pas renvoyé de réponse exploitable.")

    # Repli conservé pour permettre un retour arrière sans casser WhatsApp.
    if not settings.ollama_api_key:
        return (
            "Le service STONE AI n'est pas encore configuré. "
            "Ajoute HF_TOKEN dans les variables sécurisées du service Render."
        )

    client = ollama.Client(
        host=settings.ollama_base_url,
        headers={"Authorization": "Bearer " + settings.ollama_api_key},
    )
    response = client.chat(
        model=settings.ollama_model,
        messages=[
            {"role": "system", "content": instructions},
            *conversation,
        ],
    )
    answer = (response.message.content or "").strip()
    return answer or "Je n'ai pas pu formuler une réponse. Peux-tu reformuler ?"
