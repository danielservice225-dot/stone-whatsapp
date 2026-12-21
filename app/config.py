from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    evolution_api_url: str = ""
    evolution_api_key: str = ""
    evolution_instance: str = ""
    evolution_webhook_secret: str = ""
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    bot_name: str = "Stone"
    bot_language: str = "fr"
    bot_system_prompt: str = "Tu es un assistant WhatsApp utile, poli et professionnel. Réponds clairement et brièvement. N'invente jamais une information."
    welcome_message: str = ""
    human_handoff_keywords: str = "agent,humain,conseiller"
    database_path: str = "data/stone_whatsapp.sqlite3"
    knowledge_dir: str = "knowledge"
    log_level: str = "INFO"

    @property
    def handoff_keywords(self) -> list[str]:
        return [x.strip().lower() for x in self.human_handoff_keywords.split(",") if x.strip()]

settings = Settings()
