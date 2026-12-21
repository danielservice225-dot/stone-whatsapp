import httpx
from .config import settings

async def send_text(number: str, message: str):
    if not all([settings.evolution_api_url, settings.evolution_api_key, settings.evolution_instance]):
        raise RuntimeError("Evolution API n'est pas configurée.")
    url = f"{settings.evolution_api_url.rstrip('/')}/message/sendText/{settings.evolution_instance}"
    async with httpx.AsyncClient(timeout=25) as client:
        response = await client.post(
            url,
            headers={"apikey": settings.evolution_api_key, "Content-Type": "application/json"},
            json={"number": number, "text": message},
        )
        response.raise_for_status()
        return response.json()
