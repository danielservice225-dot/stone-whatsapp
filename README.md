# STONE WHATSAPP

Assistant IA personnel WhatsApp connecté à une API IA personnalisée via HTTP, avec FastAPI, Evolution API et SQLite.

## Fonctionnement
- Evolution API transmet les messages WhatsApp à STONE.
- STONE appelle l'API IA configurée dans `AI_API_URL` avec une requête POST sur `/chat`.
- L'authentification IA utilise `Authorization: Bearer AI_API_KEY`.
- Le corps envoyé contient `message`, `task`, `lang` et `max_new_tokens`.
- Les réponses texte JSON et les formats courants compatibles OpenAI sont pris en charge.
- Seul le numéro configuré dans `OWNER_WHATSAPP_NUMBER` est autorisé.
- La mémoire conversationnelle est conservée dans SQLite.

## Configuration Render
Renseigne les variables dans l'espace sécurisé Render :
- `EVOLUTION_API_URL`, `EVOLUTION_API_KEY`, `EVOLUTION_INSTANCE`
- `OWNER_WHATSAPP_NUMBER` au format international sans signe +.
- `AI_API_URL` : URL de base du tunnel IA (avec ou sans suffixe `/chat`).
- `AI_API_KEY` : clé de ton API IA.
- `AI_TASK=dialogue`, `AI_LANG=fr`, `AI_MAX_NEW_TOKENS=400`, `AI_TIMEOUT_SECONDS=90`.

## Webhook Evolution API
Configure l'instance `stone` avec :
- URL : `https://stone-whatsapp.onrender.com/webhook/evolution`
- Événement : `MESSAGES_UPSERT`
- Webhook activé.

Le chemin court `/webhook` est également accepté pour compatibilité.

## Vérification
- `GET /health` vérifie que le service répond et indique si les variables obligatoires sont présentes.
- Un HTTP 200 sur `/health` ne prouve pas que le webhook WhatsApp ni l'API IA fonctionnent.
- Vérifie les journaux Render pendant un message test WhatsApp.
- Ne partage jamais les clés API, QR codes ou codes OTP.

## Développement local
```bash
python -m venv .venv
pip install -r requirements.txt
uvicorn app.main:app --reload
```
