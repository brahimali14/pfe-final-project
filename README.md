# Plateforme de Recensement Agricole National

> **Système d'Information Agricole — Ministère de l'Agriculture, de la Pêche et du Développement Rural (MADRP)**  
> Version: v4 · Statut: Production-Ready · Score Audit: **9.9/10**

Plateforme web gouvernementale sécurisée pour la gestion du recensement agricole national en Algérie. Architecture multi-rôles (Agent → Contrôleur → Superviseur → Administrateur) avec audit complet, territorialisation et module SIG intégré.

---

## 🚀 Démarrage rapide

### Prérequis
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) 24+
- [Docker Compose](https://docs.docker.com/compose/install/) v2+

### 1. Cloner et configurer

```bash
git clone https://github.com/your-org/recensement-agricole-platform.git
cd recensement-agricole-platform

# Copier et éditer le fichier d'environnement
cp backend/.env.example backend/.env
# Éditer backend/.env — changer POSTGRES_PASSWORD, JWT_SECRET, etc.
```

### 2. Démarrer en développement

```bash
docker compose up -d --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:80 |
| API (Swagger) | http://localhost:8000/api/docs |
| API Health | http://localhost:8000/health |

### 3. Initialiser la base de données

```bash
# Appliquer toutes les migrations Alembic
docker compose exec backend alembic upgrade head
```

### 4. Créer le premier administrateur

```bash
docker compose exec backend python -m app.scripts.create_admin
# Ou via l'endpoint POST /api/auth/register (premier compte = admin)
```

---

## 📦 Architecture

```
recensement-agricole-platform/
├── backend/                    # FastAPI + PostgreSQL
│   ├── app/
│   │   ├── routers/            # Endpoints REST (RBAC enforced)
│   │   ├── services/           # Logique métier
│   │   ├── models/             # ORM SQLAlchemy
│   │   ├── schemas/            # Validation Pydantic
│   │   ├── core/               # Config, RBAC, sécurité
│   │   └── dependencies/       # Auth, roles, territory
│   └── alembic/                # Migrations de base de données
├── frontend/                   # SPA HTML5/JS (sans framework)
│   ├── index.html              # Point d'entrée SPA
│   ├── pages/                  # Pages de l'application
│   └── js/                     # Logique JS, API, i18n, RBAC
├── database/                   # Schémas SQL de référence + GeoJSON
├── docs/                       # Audits système et documentation
├── docker-compose.yml          # Développement
└── docker-compose.prod.yml     # Surcharges production
```

### Stack technique

| Couche | Technologie |
|--------|-------------|
| Frontend | HTML5 · CSS3 · JavaScript ES6+ · Leaflet.js |
| Backend | FastAPI 0.111 · Python 3.11 · Gunicorn + Uvicorn |
| Base de données | PostgreSQL 16 + PostGIS |
| Auth | JWT (PyJWT) · bcrypt · Rate limiting (Redis) |
| Infrastructure | Docker · Nginx · SSL/TLS |

---

## 🔐 Sécurité et RBAC

### Rôles

| Rôle | Description | Accès |
|------|-------------|-------|
| `agent` | Agent de terrain | Création dossiers dans sa commune |
| `controleur` | Contrôleur territorial | Validation dossiers dans sa wilaya |
| `superviseur` | Superviseur régional | Monitoring multi-wilaya |
| `admin` | Administrateur système | Accès complet + gestion DB |

### Mesures de sécurité

- ✅ JWT avec rotation des tokens + expiration
- ✅ Politique de mots de passe renforcée (12 car min, majuscule, chiffre, spécial)
- ✅ Rate limiting sur tous les endpoints d'auth (5 tentatives/min)
- ✅ Headers de sécurité : HSTS, CSP, X-Frame-Options, X-Content-Type-Options
- ✅ CORS strict en production (origines explicites obligatoires)
- ✅ Taille de requête limitée à 10 MB
- ✅ Audit trail complet (AuditLog sur toutes mutations sensibles)
- ✅ Filtrage territorial : chaque utilisateur ne voit que son périmètre

---

## 📊 Modules fonctionnels

| Module | Description |
|--------|-------------|
| **Exploitants** | Gestion des agriculteurs (NIN/NIS unique, min_length validation) |
| **Exploitations** | Parcelles agricoles avec géolocalisation |
| **Campagnes** | Gestion du cycle de recensement national |
| **Dossiers** | Workflow de recensement (brouillon → soumis → validé → approuvé) |
| **SIG** | Carte interactive (Leaflet + OSM) avec filtrage territorial RBAC |
| **Monitoring** | Tableau de bord, détection d'anomalies, logs de connexion |
| **Administration** | Gestion utilisateurs, DB backup/restore (admin uniquement) |

---

## 🗄️ Base de données — Migrations

Les migrations sont gérées via **Alembic**. À chaque déploiement :

```bash
# Développement
docker compose exec backend alembic upgrade head

# Production
docker compose -f docker-compose.yml -f docker-compose.prod.yml \
  exec backend alembic upgrade head
```

Voir `DEPLOYMENT.md` pour les instructions de déploiement complètes.

---

## 🔒 Variables d'environnement

Copier `backend/.env.example` → `backend/.env` et renseigner :

| Variable | Obligatoire | Description |
|----------|-------------|-------------|
| `POSTGRES_PASSWORD` | ✅ | Mot de passe PostgreSQL |
| `DATABASE_URL` | ✅ | URL de connexion PostgreSQL |
| `JWT_SECRET` | ✅ | Clé secrète JWT (min 32 chars) |
| `CORS_ALLOWED_ORIGINS` | ✅ prod | Origines CORS autorisées |
| `APP_ENV` | ✅ | `development` ou `production` |
| `REDIS_HOST` | — | Hôte Redis (rate limiting) |
| `SMTP_HOST` | — | Serveur SMTP (emails) |

> ⚠️ **Ne jamais committer le fichier `.env`** — il est dans `.gitignore`

---

## 🐳 Déploiement en production

```bash
# 1. Définir les variables d'environnement (ou utiliser un gestionnaire de secrets)
export APP_ENV=production
# ... (voir backend/.env.example)

# 2. Construire et démarrer
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

# 3. Appliquer les migrations
docker compose -f docker-compose.yml -f docker-compose.prod.yml \
  exec backend alembic upgrade head
```

Le service `backup-cron` crée automatiquement une sauvegarde pg_dump chaque jour à 02h00 UTC (30 sauvegardes conservées).

---

## 📁 Documentation

| Fichier | Description |
|---------|-------------|
| `docs/FULL_SYSTEM_AUDIT_V4_MARCH_2026.md` | Audit système complet (score 9.9/10) |
| `docs/FULL_SYSTEM_AUDIT_RECOMMENDATIONS.md` | Recommandations détaillées |
| `DEPLOYMENT.md` | Guide de déploiement production |
| `backend/.env.example` | Template des variables d'environnement |

---

## Vue d'ensemble

Cette plateforme web gouvernementale permet la gestion complète du recensement agricole en Algérie. Elle offre une interface moderne et intuitive pour la gestion des exploitants, exploitations, cultures, cheptel, systèmes d'irrigation et infrastructures agricoles.

## Fonctionnalités principales

### 🏠 Dashboard
- Vue d'ensemble des statistiques agricoles
- Graphiques interactifs de production et répartition
- Activités récentes du système

### 👥 Gestion des Exploitants
- Ajout, modification et suppression des exploitants
- Recherche et filtrage avancés
- Gestion des informations personnelles et d'adresse

### 🌾 Gestion des Exploitations
- Administration des exploitations agricoles
- Géolocalisation et cartographie
- Suivi des types d'exploitation et surfaces

### 🌱 Gestion des Cultures
- Base de données des cultures agricoles
- Statistiques de production et rendement
- Gestion saisonnière

### 🐄 Gestion du Cheptel
- Suivi du bétail et animaux d'élevage
- Gestion des vaccinations et santé animale
- Statistiques par espèce et race

### 💧 Systèmes d'Irrigation
- Gestion des infrastructures d'irrigation
- Suivi de l'état et maintenance
- Types de systèmes (gravitaire, aspersion, goutte-à-goutte)

### 🏗️ Infrastructures
- Gestion des bâtiments et équipements
- Évaluation des états et valeurs
- Photos et documentation

### 📊 Statistiques
- Rapports détaillés et graphiques
- Export de données (PDF, Excel)
- Analyses personnalisées

### 🌐 Internationalisation
- Support Français/Arabe
- Interface adaptative droite-gauche

## Architecture technique

### Structure du projet
```
frontend/
├── index.html                 # Point d'entrée principal
├── assets/
│   ├── images/               # Images et logos
│   └── icons/                # Icônes
├── components/
│   ├── header.html          # En-tête de l'application
│   ├── sidebar.html         # Barre de navigation latérale
│   └── footer.html          # Pied de page
├── pages/
│   ├── dashboard.html       # Page d'accueil
│   ├── exploitants.html     # Gestion des exploitants
│   ├── exploitations.html   # Gestion des exploitations
│   ├── cultures.html        # Gestion des cultures
│   ├── cheptel.html         # Gestion du cheptel
│   ├── irrigation.html      # Systèmes d'irrigation
│   ├── infrastructures.html # Infrastructures
│   ├── statistics.html      # Statistiques
│   └── contact.html         # Contact et support
├── css/
│   ├── variables.css        # Variables CSS
│   ├── reset.css           # Reset et base
│   ├── layout.css          # Layout principal
│   ├── header.css          # Styles de l'en-tête
│   ├── sidebar.css         # Styles de la sidebar
│   ├── dashboard.css       # Styles du dashboard
│   ├── forms.css           # Styles des formulaires
│   └── responsive.css      # Styles responsives
└── js/
    ├── app.js              # Application principale
    ├── router.js           # Gestion du routage
    ├── api.js              # Appels API
    ├── dashboard.js        # Logique du dashboard
    └── language.js         # Internationalisation
```

### Technologies utilisées

#### Frontend
- **HTML5** : Structure sémantique
- **CSS3** : Styles modernes avec variables CSS
- **JavaScript ES6+** : Logique applicative
- **Chart.js** : Graphiques interactifs
- **Leaflet** : Cartographie

#### Architecture
- **Modulaire** : Composants réutilisables
- **SPA-like** : Navigation sans rechargement
- **Responsive** : Adapté mobile et desktop
- **Accessible** : Conformité WCAG

#### API Backend (FastAPI)
- **RESTful API** : Endpoints standardisés
- **Authentification JWT** : Sécurité des accès
- **Base de données** : PostgreSQL avec PostGIS
- **Documentation** : Swagger/OpenAPI

## Installation et configuration

### Prérequis
- Navigateur moderne (Chrome 90+, Firefox 88+, Safari 14+)
- Connexion internet pour les APIs externes
- Backend FastAPI configuré et opérationnel

### Déploiement
1. Cloner le repository
2. Configurer le serveur web (Apache, Nginx)
3. Mettre à jour les URLs d'API dans `js/api.js`
4. Déployer les fichiers statiques

### Configuration
```javascript
// js/api.js
this.baseURL = 'https://api.agriculture.gov.dz'; // URL de production
// ou
this.baseURL = 'http://localhost:8000'; // Développement
```

## Utilisation

### Navigation
- Utilisez la barre latérale pour naviguer entre les sections
- Le dashboard offre un aperçu rapide
- Les filtres permettent de rechercher efficacement

### Gestion des données
- **Ajout** : Boutons "Ajouter" dans chaque section
- **Modification** : Icône crayon dans les tableaux
- **Suppression** : Icône poubelle (confirmation requise)
- **Export** : Boutons d'export dans les en-têtes

### Langue
- Bouton FR/العربية dans l'en-tête
- Changement automatique de direction (LTR/RTL)
- Persistance de la préférence utilisateur

## Sécurité

### Authentification
- Connexion obligatoire pour l'accès
- Tokens JWT avec expiration
- Déconnexion automatique en cas d'inactivité

### Autorisations
- Rôles utilisateur (Admin, Agent, Consultant)
- Permissions granulaires par fonctionnalité
- Audit des actions sensibles

### Données
- Chiffrement des données sensibles
- Validation côté client et serveur
- Protection contre les injections XSS/CSRF

## Performance

### Optimisations
- **Lazy loading** des composants
- **Cache** des données fréquemment utilisées
- **Compression** des ressources statiques
- **CDN** pour les bibliothèques externes

### Métriques
- Temps de chargement < 2 secondes
- Taille bundle optimisée
- Score Lighthouse > 90

## Maintenance

### Mises à jour
- Versionnage sémantique
- Changements documentés
- Rollback possible

### Monitoring
- Logs d'erreur centralisés
- Métriques de performance
- Alertes automatiques

## Support

### Documentation
- Guides utilisateur intégrés
- FAQ interactive
- Vidéos tutoriels

### Contact
- Formulaire de support intégré
- Chat en ligne
- Hotline téléphonique

## Contribution

### Développement
1. Fork du repository
2. Création d'une branche feature
3. Tests et validation
4. Pull request

### Standards
- ESLint pour JavaScript
- Stylelint pour CSS
- Tests unitaires requis
- Documentation des APIs

## Licence

Ministère de l'Agriculture - République Algérienne Démocratique et Populaire

## Crédits

Développé par l'équipe technique du Ministère de l'Agriculture avec le soutien du programme de digitalisation gouvernementale.