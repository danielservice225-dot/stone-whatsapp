# STONE WHATSAPP

Assistant IA personnel WhatsApp basé sur FastAPI et Evolution API.

## Architecture
- `stone-whatsapp` reçoit les événements Evolution API, filtre le numéro propriétaire, conserve l'historique et envoie les réponses.
- Le modèle STONE actuel est servi séparément par le Space privé `danielservice/stone-ai-api`.
- Le fournisseur Ollama reste disponible comme solution de repli tant que HF_TOKEN n'est pas configuré.

## Configuration Render
Ajouter dans les variables sécurisées :
- `STONE_SPACE_ID=danielservice/stone-ai-api`
- `HF_TOKEN` : jeton Hugging Face avec permission Read sur le Space privé.
- Conserver les variables Evolution API et le numéro propriétaire déjà configurés.

Ne jamais placer un jeton dans GitHub, le code source ou les messages WhatsApp.

## Webhook Evolution API
Conserver l'URL déjà configurée :
`https://stone-whatsapp.onrender.com/webhook/evolution`

L'événement attendu est `MESSAGES_UPSERT`. Les groupes et les numéros autres que le propriétaire sont ignorés.

## Déploiement et limites
Le service WhatsApp existant reste indépendant du modèle. Le Space ZeroGPU peut dormir après une période d'inactivité et son GPU gratuit est soumis à quota et file d'attente. Pour la production, prévoir un stockage persistant pour SQLite ; le disque éphémère du plan gratuit Render ne garantit pas la conservation des conversations.

## Démarrage local
`pip install -r requirements.txt`
`uvicorn app.main:app --reload`
