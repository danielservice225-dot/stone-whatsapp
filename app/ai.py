from google import genai
from google.genai import types
from .config import settings
from .knowledge import retrieve

def generate_reply(user_text: str, messages: list[dict]) -> str:
    if not settings.gemini_api_key or settings.gemini_api_key == "replace_me":
        return "Le service IA n'est pas encore configuré. L'administrateur doit ajouter la clé Gemini."
    client = genai.Client(api_key=settings.gemini_api_key)
    context = retrieve(user_text)
    instructions = settings.bot_system_prompt
    if context:
        instructions += "\n\nInformations de référence (à utiliser si pertinentes) :\n" + context
    contents = []
    for item in messages[-12:]:
        role = "model" if item["role"] == "assistant" else "user"
        contents.append(types.Content(role=role, parts=[types.Part.from_text(text=item["content"])]))
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=contents,
        config=types.GenerateContentConfig(system_instruction=instructions, temperature=0.4),
    )
    return (response.text or "").strip() or "Je n'ai pas pu formuler une réponse. Peux-tu reformuler ?"
