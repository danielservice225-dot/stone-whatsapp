# STONE WHATSAPP

Assistant IA personnel WhatsApp, basé sur FastAPI, Evolution API et STONE.

## Mode personnel
- Le numéro WhatsApp Business dédié héberge l'identité WhatsApp de STONE.
- Seul le numéro personnel défini dans `OWNER_WHATSAPP_NUMBER` est autorisé à lui donner des instructions.
- Les messages des autres numéros et des groupes sont ignorés.
- La mémoire conversationnelle est conservée dans SQLite (sur un stockage persistant en production).
- Les actions externes doivent être ajoutées via des outils connectés et contrôlés ; le modèle ne doit jamais prétendre avoir effectué une action sans résultat vérifié.

## Configuration
Renseigne les variables dans l'espace sécurisé de l'hébergeur, jamais dans GitHub :
- `EVOLUTION_API_URL`, `EVOLUTION_API_KEY`, `EVOLUTION_INSTANCE`
- `EVOLUTION_WEBHOOK_SECRET`
- `OWNER_WHATSAPP_NUMBER` : numéro personnel autorisé, avec indicatif pays et sans signe +.
- `STONE_SPACE_ID=danielservice/stone-ai-api`
- `HF_TOKEN` : jeton Hugging Face avec permission Read sur le Space privé.
- `OLLAMA_API_KEY` reste facultatif comme solution de repli.

Configure le webhook Evolution API vers :
`https://stone-whatsapp.onrender.com/webhook/evolution`
Abonne-le à l'événement `MESSAGES_UPSERT`.

## Sécurité
- Ne partage jamais les clés API, codes OTP, QR codes ou identifiants.
- Seul le numéro propriétaire configuré est autorisé.
- Les actions à impact externe (paiement, suppression, publication, envoi important) doivent demander une confirmation.
- Vérifie la compatibilité du payload avec la version Evolution API déployée.
- Pour la production, utilise une base PostgreSQL ou un disque persistant : le système de fichiers d'un service gratuit peut être éphémère.

## Architecture STONE AI
Le modèle principal existant est servi séparément par le Space privé `danielservice/stone-ai-api`. Le service WhatsApp l'appelle avec Gradio Client. Le checkpoint n'est ni remplacé ni réentraîné.
Le Space gratuit ZeroGPU peut dormir après une période d'inactivité et son GPU est soumis à quota et file d'attente.

## Limites actuelles
Ce dépôt constitue le socle WhatsApp personnel : réception, filtrage propriétaire, réponse IA et mémoire locale. Les outils d'exécution GitHub, Gmail, Render, Vercel et les tâches planifiées ne sont pas encore implémentés dans ce backend. Evolution API est hébergée et configurée séparément.

## Démarrage local
1. Python 3.11+
2. `python -m venv .venv`
3. Active l'environnement puis `pip install -r requirements.txt`
4. Copie `.env.example` vers `.env` et complète les variables.
5. `uvicorn app.main:app --reload`

API : `http://localhost:8000`; documentation : `/docs`.
