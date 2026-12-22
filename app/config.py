from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    evolution_api_url: str = ""
    evolution_api_key: str = ""
    evolution_instance: str = ""
    evolution_webhook_secret: str = ""
    owner_whatsapp_number: str = ""
    # STONE AI hébergé sur Hugging Face Spaces (privé).
    stone_space_id: str = "danielservice/stone-ai-api"
    hf_token: str = ""
    # Fournisseur de secours conservé pour faciliter le retour arrière.
    ollama_api_key: str = ""
    ollama_base_url: str = "https://ollama.com"
    ollama_model: str = "glm-5.3-flash"
    bot_name: str = "Stone"
    bot_language: str = "fr"
    bot_system_prompt: str = (
        "Tu es STONE, l'assistant IA personnel et autonome de ton propriétaire. "
        "Tu l'aides à organiser son travail, réfléchir, rechercher des informations, "
        "préparer des actions et utiliser les outils qui seront explicitement connectés. "
        "Réponds en français, de façon claire, professionnelle et concise. "
        "N'affirme jamais avoir exécuté une action si aucun outil ne l'a réellement confirmée. "
        "Ne demande jamais de mots de passe, codes OTP, clés API ou QR codes dans WhatsApp. "
        "Demande confirmation avant tout paiement, suppression, publication ou message externe important. "
        "Si un outil n'est pas encore connecté, explique honnêtement cette limite."
    )
    welcome_message: str = ""
    human_handoff_keywords: str = ""
    database_path: str = "data/stone_whatsapp.sqlite3"
    knowledge_dir: str = "knowledge"
    log_level: str = "INFO"

    @property
    def handoff_keywords(self) -> list[str]:
        return [x.strip().lower() for x in self.human_handoff_keywords.split(",") if x.strip()]

    @property
    def owner_number_digits(self) -> str:
        return "".join(ch for ch in self.owner_whatsapp_number if ch.isdigit())

settings = Settings()
