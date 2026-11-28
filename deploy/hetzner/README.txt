Rombo Voyage — déploiement Hetzner / VPS
========================================

1. Copier deploy/hetzner/env.example vers .env à la racine du projet
2. Renseigner SECRET_KEY, mots de passe, domaine
3. Éditer deploy/hetzner/Caddyfile (domaine)
4. Lancer :
     docker compose -f docker-compose.yml -f docker-compose.hetzner.yml up -d --build
5. (Optionnel) Activer le service caddy dans docker-compose.hetzner.yml

Pour revenir à Railway : pousser le repo et laisser railway.toml + Dockerfile
gérer le build (Postgres/Redis via plugins Railway).
