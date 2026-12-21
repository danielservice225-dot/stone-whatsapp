# Stone WhatsApp

Assistant WhatsApp IA configurable, basé sur FastAPI et Evolution API.

## Fonctions
- Webhook Evolution API avec validation des événements et déduplication des messages.
- Réponses IA via Google Gemini (clé et modèle configurables).
- Instructions, identité, langue et message d'accueil personnalisables.
- Mémoire conversationnelle SQLite (remplaçable par PostgreSQL).
- Recherche contextuelle simple dans les fichiers texte de `knowledge/`.
- Mode transfert humain configurable par mots-clés.
- Endpoints de santé et de statut.

## Démarrage local
1. Python 3.11+
2. `python -m venv .venv`
3. Active l'environnement puis `pip install -r requirements.txt`
4. Copie `.env.example` vers `.env` et complète les valeurs.
5. `uvicorn app.main:app --reload`

API : `http://localhost:8000`; documentation : `/docs`.

## Configuration
Complète `.env` avec les accès Evolution API et Gemini. Ne publie jamais le fichier `.env`.
Ajoute tes propres informations dans `knowledge/` (fichiers .txt ou .md). Les consignes du bot se règlent avec `BOT_SYSTEM_PROMPT`.

## Webhook
Configure Evolution API pour envoyer les événements de messages reçus à :
`https://TON-DOMAINE/webhook/evolution`

L'API ignore les messages sortants et les événements non pertinents. Vérifie le format exact des événements de ta version Evolution API avant la mise en production.

## Déploiement
Un `Dockerfile` est fourni. Configure les variables d'environnement sur ton hébergeur et monte un volume persistant sur `/app/data` pour conserver la mémoire SQLite. Pour plusieurs instances, utilise PostgreSQL/Redis avant mise en production.

## Sécurité et limites
- Les clés restent dans les variables d'environnement.
- Configure `WEBHOOK_SECRET` si ton infrastructure permet de transmettre un secret au webhook.
- Prévois HTTPS, limitation de débit et authentification d'administration avant exposition publique.
- La recherche locale est volontairement légère ; ce socle n'intègre pas encore ChromaDB ni n8n.
- Le dépôt de référence est sous licence MIT ; ce projet est une implémentation indépendante inspirée de son architecture, pas une copie certifiée identique.

## Licence
MIT
