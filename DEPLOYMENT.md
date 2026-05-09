# Guide de Déploiement — Recensement Agricole Platform

> Ce guide couvre le déploiement en environnement de test production et production réelle.

---

## Prérequis

- Docker Desktop 24+ / Docker Engine 24+
- Docker Compose v2+
- Minimum 4 GB RAM, 20 GB disque
- Domaine + certificat SSL (production)

---

## 1. Configuration de l'environnement

```bash
# Copier le template
cp backend/.env.example backend/.env

# Éditer avec de vraies valeurs
nano backend/.env
```

### Variables obligatoires

```env
APP_ENV=production

# PostgreSQL — utiliser un mot de passe fort (min 20 caractères)
POSTGRES_PASSWORD=<STRONG_RANDOM_PASSWORD>
DATABASE_URL=postgresql+psycopg2://postgres:<STRONG_RANDOM_PASSWORD>@db:5432/recensement_agricole

# JWT — générer avec: python -c "import secrets; print(secrets.token_hex(32))"
JWT_SECRET=<64_HEX_CHARS>

# CORS — domaines autorisés (obligatoire en production)
CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# Cookies
COOKIE_DOMAIN=.yourdomain.com
COOKIE_SAMESITE_PROD=strict
```

---

## 2. Certificats SSL (production)

```bash
# Créer les dossiers
mkdir -p ssl/prod

# Option A : Let's Encrypt (recommandé)
certbot certonly --standalone -d yourdomain.com
cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem ssl/prod/cert.pem
cp /etc/letsencrypt/live/yourdomain.com/privkey.pem   ssl/prod/key.pem

# Option B : Certificat auto-signé (test seulement)
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout ssl/prod/key.pem -out ssl/prod/cert.pem \
  -subj "/C=DZ/ST=Alger/O=MADRP/CN=yourdomain.com"
```

---

## 3. Déploiement

```bash
# Build et démarrage
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

# Vérifier que tous les services sont healthy
docker compose ps
```

### Services attendus

| Service | Status | Port |
|---------|--------|------|
| `db` | healthy | interne |
| `redis` | healthy | interne |
| `backend` | healthy | interne |
| `frontend` | running | 80, 443 |
| `backup-cron` | running | — |

---

## 4. Migrations de base de données ⚠️ OBLIGATOIRE

> À exécuter **à chaque déploiement** et lors de la première installation.

```bash
# Appliquer toutes les migrations
docker compose -f docker-compose.yml -f docker-compose.prod.yml \
  exec backend alembic upgrade head

# Vérifier l'état
docker compose -f docker-compose.yml -f docker-compose.prod.yml \
  exec backend alembic current
```

---

## 5. Créer le premier compte administrateur

```bash
# Via l'API (premier utilisateur créé devient admin si la DB est vide)
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "email": "admin@yourdomain.com",
    "password": "VotreMotDePasse123!",
    "role": "admin"
  }'
```

---

## 6. Vérifications post-déploiement

```bash
# Health check API
curl https://yourdomain.com/api/health

# Vérifier les headers de sécurité
curl -I https://yourdomain.com | grep -E "(X-Frame|X-Content|Strict-Transport|Content-Security)"

# Logs backend
docker compose -f docker-compose.yml -f docker-compose.prod.yml logs backend --tail=50

# Tester la connexion DB
docker compose -f docker-compose.yml -f docker-compose.prod.yml \
  exec db psql -U postgres -d recensement_agricole -c "\dt" | head -20
```

---

## 7. Sauvegardes automatiques

Le service `backup-cron` tourne en arrière-plan et :
- Crée une sauvegarde pg_dump gzippée chaque jour à **02h00 UTC**
- Conserve les **30 dernières sauvegardes** (rotation automatique)
- Stocke dans le volume Docker `backups`

### Gestion manuelle des sauvegardes

Via l'interface Admin → Base de données (accessible aux `admin` uniquement) :
- Créer une sauvegarde immédiate
- Télécharger une sauvegarde
- Restaurer depuis un fichier

---

## 8. Mises à jour

```bash
# 1. Mettre à jour le code
git pull origin main

# 2. Rebuild
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

# 3. Appliquer les nouvelles migrations
docker compose -f docker-compose.yml -f docker-compose.prod.yml \
  exec backend alembic upgrade head
```

---

## 9. Rollback

```bash
# Annuler la dernière migration
docker compose -f docker-compose.yml -f docker-compose.prod.yml \
  exec backend alembic downgrade -1

# Ou restaurer depuis une sauvegarde (via Admin → Base de données)
```

---

## 10. Monitoring

```bash
# Logs en temps réel
docker compose -f docker-compose.yml -f docker-compose.prod.yml logs -f

# Stats des conteneurs
docker stats

# Taille des volumes
docker system df -v
```

---

## Variables d'environnement — Référence complète

Voir `backend/.env.example` pour la documentation complète de chaque variable.

---

*Plateforme de Recensement Agricole National — MADRP — Algérie*
