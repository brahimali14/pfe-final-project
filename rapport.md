---

**République Algérienne Démocratique et Populaire**  
**Ministère de l'Agriculture et du Développement Rural**

---

# Plateforme de Recensement Agricole National

## Système d'Information Géographique pour la Gestion du Recensement Agricole

---

**Version :** 4.0  
**Statut :** Production  
**Date :** Mai 2026

---

**Équipe de développement :**  
Projet multi-sous-groupes — Génie Logiciel, Master 1

**Encadrement :**  
[Nom de l'encadrant]

---

<br>

# Résumé

La Plateforme de Recensement Agricole National est un système d'information complet destiné à moderniser et digitaliser le processus de recensement agricole en Algérie. Développée avec une architecture moderne (FastAPI, PostgreSQL/PostGIS, et une interface SPA en JavaScript vanilla), la plateforme couvre l'ensemble du cycle de vie des données agricoles : de la gestion des exploitants et exploitations à la collecte de données détaillées sur les cultures, l'élevage, les équipements, les ressources en eau, le financement et les assurances. Elle intègre un système d'information géographique (SIG) basé sur Leaflet pour la visualisation cartographique des données, un moteur de workflow pour le suivi des dossiers de recensement, un contrôle d'accès basé sur les rôles (RBAC) avec une territorialisation fine, et des modules de monitoring avancés (journaux d'audit, détection d'anomalies, surveillance des connexions). Le système supporte le bilinguisme français-arabe et déploie une interface adaptée aux besoins des agents de terrain, contrôleurs, superviseurs et administrateurs.

**Mots-clés :** Recensement agricole, SIG, FastAPI, PostgreSQL, SPA, RBAC, Algérie

<br>

# Abstract

The National Agricultural Census Platform is a comprehensive information system designed to modernize and digitize the agricultural census process in Algeria. Built with a modern architecture (FastAPI, PostgreSQL/PostGIS, and a vanilla JavaScript SPA frontend), the platform covers the entire agricultural data lifecycle: from farmer and farm management to detailed data collection on crops, livestock, equipment, water resources, financing, and insurance. It integrates a Geographic Information System (GIS) based on Leaflet for cartographic data visualization, a workflow engine for census dossier tracking, role-based access control (RBAC) with fine-grained territorial scoping, and advanced monitoring modules (audit logs, anomaly detection, login monitoring). The system supports French-Arabic bilingualism and deploys an interface adapted to the needs of field agents, controllers, supervisors, and administrators.

**Keywords:** Agricultural census, GIS, FastAPI, PostgreSQL, SPA, RBAC, Algeria

<br>

---

# Liste des Figures / Tableaux / Algorithmes

## Figures

| Figure | Description |
|--------|-------------|
| Figure 1 | Architecture globale de la plateforme |
| Figure 2 | Diagramme de déploiement Docker |
| Figure 3 | Modèle de données simplifié (entités principales) |
| Figure 4 | Interface SIG — Carte interactive Leaflet |
| Figure 5 | Workflow de recensement — Cycle de vie d'un dossier |
| Figure 6 | Architecture RBAC — Hiérarchie des rôles |
| Figure 7 | Flux d'authentification et refresh token |
| Figure 8 | Dashboard — Indicateurs clés de performance |
| Figure 9 | Assistant de recensement — Étapes du wizard |
| Figure 10 | Structure de l'équipe et sous-groupes |

## Tableaux

| Tableau | Description |
|---------|-------------|
| Tableau 1 | Technologies utilisées |
| Tableau 2 | Rôles et permissions (RBAC) |
| Tableau 3 | Liste des endpoints API principaux |
| Tableau 4 | Modèles de données principaux (entités et attributs) |
| Tableau 5 | Répartition des sous-groupes et responsabilités |
| Tableau 6 | Outils de développement et de collaboration |
| Tableau 7 | Pages de l'interface SPA |
| Tableau 8 | Statistiques de la base de données (volume, tables) |

## Algorithmes

| Algorithme | Description |
|------------|-------------|
| Algorithme 1 | Authentification JWT avec refresh token |
| Algorithme 2 | Filtrage territorial (Territorial RBAC) |
| Algorithme 3 | Détection d'anomalies sur les données de recensement |
| Algorithme 4 | Pagination et filtrage côté serveur |
| Algorithme 5 | Workflow de validation des dossiers |
| Algorithme 6 | Synchronisation des relations many-to-many |

<br>

---

# Introduction Générale

## Contexte

L'Algérie, premier pays d'Afrique par sa superficie, possède un secteur agricole stratégique pour sa sécurité alimentaire et son développement économique. Le ministère de l'Agriculture et du Développement Rural conduit périodiquement des recensements agricoles nationaux afin de collecter des données exhaustives sur les exploitations agricoles, les cultures, l'élevage, et les infrastructures rurales.

Ces recensements sont essentiels pour :
- L'élaboration des politiques agricoles nationales
- La planification des investissements et des subventions
- Le suivi de la sécurité alimentaire
- L'analyse des tendances et l'évaluation des programmes

Cependant, les méthodes traditionnelles de collecte de données (questionnaires papier, saisie manuelle) présentent des limites importantes en termes de délais, de fiabilité et de capacité d'analyse.

## Problématique

Face à l'ampleur et à la complexité du recensement agricole national, plusieurs défis majeurs se posent :

1. **Volume et dispersion des données** : Des milliers d'exploitants répartis sur 58 wilayas et plus de 1500 communes, chacun avec des parcelles, cultures, cheptels et équipements diversifiés.

2. **Hétérogénéité des profils utilisateurs** : Agents de terrain, contrôleurs, superviseurs régionaux et administrateurs centraux ont des besoins et des droits d'accès radicalement différents.

3. **Couverture géographique** : Nécessité de localiser précisément chaque exploitation et de visualiser la répartition spatiale des données agricoles.

4. **Multiplicité des données** : Chaque dossier de recensement comporte 10 sections thématiques (identification, superficies, cultures, élevage, équipements, eau, financement, assurances, environnement), nécessitant une structuration fine.

5. **Traçabilité et conformité** : Exigence de journaux d'audit complets, de détection d'anomalies et de workflows de validation pour garantir l'intégrité des données.

6. **Bilinguisme** : L'interface doit être disponible en français et en arabe pour couvrir l'ensemble des utilisateurs.

## Objectifs

L'objectif général est de concevoir et développer une plateforme web complète pour la gestion numérique du recensement agricole national. Les objectifs spécifiques sont :

- **Objectif 1** : Centraliser l'ensemble des données agricoles dans une base de données unique et spatialisée (PostGIS).
- **Objectif 2** : Offrir une interface de saisie assistée (wizard multi-étapes) pour les agents de terrain.
- **Objectif 3** : Intégrer un module SIG pour la visualisation cartographique interactive des exploitations.
- **Objectif 4** : Mettre en place un contrôle d'accès basé sur les rôles avec territorialisation fine.
- **Objectif 5** : Assurer la traçabilité complète des opérations via des journaux d'audit.
- **Objectif 6** : Implémenter des mécanismes de détection d'anomalies et de validation.
- **Objectif 7** : Fournir des tableaux de bord et des indicateurs de performance en temps réel.
- **Objectif 8** : Garantir la sécurité des données (authentification JWT, sessions, rate limiting, HTTPS).

## Approche (Travail Multi Sous-Groupes)

Le projet a été organisé en sous-groupes de travail spécialisés, chacun responsable d'un domaine fonctionnel ou technique :

| Sous-groupe | Responsabilité |
|-------------|----------------|
| **SG-Auth** | Authentification, autorisation, RBAC, sessions |
| **SG-Core** | Modèle de données, base de données, migrations |
| **SG-API** | Routes API, services métier, validation |
| **SG-Front** | Interface utilisateur, composants SPA, i18n |
| **SG-SIG** | Module cartographique Leaflet, GeoJSON, analyses spatiales |
| **SG-Wizard** | Assistant de recensement multi-étapes |
| **SG-Monitoring** | Audit, anomalies, logs, tableau de bord |
| **SG-Infra** | Docker, déploiement, CI/CD, sécurité |

Chaque sous-groupe a travaillé de manière itérative avec des points d'intégration réguliers, suivis via un gestionnaire de tickets et des revues de code croisées.

## Organisation du Rapport

Le présent rapport est structuré en plusieurs chapitres :

- **Chapitre 1** présente le domaine agricole, analyse l'existant, détaille la problématique et les objectifs fonctionnels et techniques.
- **Chapitre 2** décrit l'organisation du projet : structure des équipes, rôles, outils de collaboration et vision globale de la plateforme.
- **Chapitre 3** (à développer) détaillera l'architecture technique.
- **Chapitre 4** (à développer) présentera l'implémentation et les résultats.

---

# Chapitre 1 : Présentation et Analyse du Domaine

## 1.1 Présentation du Domaine

### 1.1.1 Le Secteur Agricole en Algérie

L'agriculture algérienne représente un pilier fondamental de l'économie nationale :
- **Superficie agricole utile** : ~8,5 millions d'hectares
- **Population active agricole** : ~20% de la population active
- **Productions principales** : Céréales (blé, orge), oléiculture, arboriculture fruitière, maraîchage, élevage (ovin, bovin, caprin), aviculture, apiculture
- **Défis** : Stress hydrique, morcellement des exploitations, exode rural, changements climatiques

### 1.1.2 Le Recensement Agricole

Le recensement agricole est une opération statistique d'envergure nationale qui vise à :
1. Déterminer le nombre et la structure des exploitations agricoles
2. Collecter des données sur les superficies cultivées, les types de cultures, les rendements
3. Recenser le cheptel et les productions animales
4. Évaluer les équipements et infrastructures agricoles
5. Analyser les modes de faire-valoir, le financement et les assurances
6. Cartographier la répartition spatiale des activités agricoles

### 1.1.3 Acteurs du Système

| Acteur | Rôle | Niveau |
|--------|------|--------|
| Agent de terrain | Collecte les données sur le terrain | Commune |
| Contrôleur | Valide et contrôle les dossiers | Wilaya |
| Superviseur | Supervise et analyse les données | Multi-wilaya |
| Administrateur | Gère le système et les utilisateurs | National |

## 1.2 Analyse de l'Existant

### 1.2.1 Solutions Actuelles

Plusieurs systèmes coexistents ou antérieurs ont été identifiés :

| Système | Type | Forces | Faiblesses |
|---------|------|--------|------------|
| Recensement papier traditionnel | Manuel | Simple, peu coûteux | Lent, erreurs de saisie, perte de données |
| Tableurs Excel | Numérique décentralisé | Flexible, accessible | Pas de centralisation, conflits de versions |
| Applications desktop (C# / VB) | Poste de travail | Rapide en local | Déploiement complexe, pas de collaboration |
| Systèmes SIG propriétaires (ArcGIS) | Cartographique | Fonctionnalités avancées | Coût élevé, courbe d'apprentissage, verrouillage éditeur |

### 1.2.2 Processus Actuel de Recensement

Le processus traditionnel suit ces étapes :
1. **Planification** : Définition des campagnes et des zones cibles
2. **Distribution** : Envoi de questionnaires papier aux agents
3. **Collecte terrain** : Remplissage manuel des questionnaires
4. **Saisie** : Transcription dans un système informatique (souvent décalée)
5. **Contrôle** : Vérification manuelle par les contrôleurs
6. **Validation** : Approbation par les superviseurs
7. **Analyse** : Production de rapports et de statistiques

### 1.2.3 Systèmes Concurrents et Références

| Solution | Éditeur | Fonctionnalités | Limites |
|----------|---------|-----------------|---------|
| ArcGIS Survey123 | Esri | Collecte mobile, SIG intégré | Coût licence, dépendance au cloud |
| ODK (Open Data Kit) | Open Source | Collecte offline, formulaire flexible | Pas de RBAC natif, interface limitée |
| DHIS2 | HISP | Dashboard, rapports | Orienté santé, pas de fonctionnalités SIG avancées |
| Agristat | FAO | Standards internationaux | Pas de plateforme spécifique, documentation uniquement |

## 1.3 Limites des Solutions Actuelles

Les solutions existantes présentent des limitations significatives :

### 1.3.1 Limitations Fonctionnelles
- **Absence d'intégration verticale** : Aucune solution ne couvre l'ensemble du cycle de vie (collecte → contrôle → validation → analyse)
- **Manque de territorialisation** : Les droits d'accès sont rarement ajustés à la hiérarchie administrative algérienne (wilaya/commune)
- **Bilinguisme insuffisant** : Peu de solutions offrent une interface arabe complète
- **Workflow manuel** : Les processus de validation restent largement manuels

### 1.3.2 Limitations Techniques
- **Architecture monolithique** : Difficile à maintenir et à faire évoluer
- **Couverture réseau** : Les solutions cloud supposent une connectivité permanente, rare sur le terrain
- **Interopérabilité** : Formats de données propriétaires, export limité
- **Performance** : Les solutions SIG traditionnelles sont lentes sur de grands volumes de données

### 1.3.3 Limitations Sécuritaires
- **Authentification faible** : Souvent mot de passe unique, pas de 2FA
- **Traçabilité absente** : Aucun journal d'audit des opérations
- **Contrôle d'accès rudimentaire** : Pas de granularité fine des permissions

## 1.4 Détails de la Problématique

La problématique centrale se décline en plusieurs axes :

**Axe 1 — Gestion des données agricoles** : Comment structurer, stocker et interroger efficacement des données agricoles complexes et volumineuses (exploitants, exploitations, parcelles, cultures, élevage, équipements) avec une composante spatiale forte ?

**Axe 2 — Multiplicité des utilisateurs** : Comment offrir une expérience adaptée à chaque profil (agent, contrôleur, superviseur, admin) tout en garantissant la sécurité et la confidentialité des données ?

**Axe 3 — Collecte et validation** : Comment faciliter la saisie des données terrain tout en assurant leur qualité via des mécanismes de validation automatique et de workflow ?

**Axe 4 — Visualisation géographique** : Comment intégrer efficacement la dimension spatiale des données agricoles dans une interface web interactive et performante ?

**Axe 5 — Traçabilité et conformité** : Comment garantir la transparence et l'intégrité des opérations de recensement via des logs d'audit et une détection proactive des anomalies ?

## 1.5 Objectifs Fonctionnels et Techniques

### 1.5.1 Objectifs Fonctionnels

| ID | Objectif | Priorité |
|----|----------|----------|
| F01 | Gestion complète des exploitants (CRUD + recherche) | Haute |
| F02 | Gestion des exploitations avec localisation géographique | Haute |
| F03 | Assistant de recensement multi-étapes (10 sections) | Haute |
| F04 | Carte interactive SIG avec couches et popups | Haute |
| F05 | Workflow de validation des dossiers (soumission → contrôle → validation) | Haute |
| F06 | Tableaux de bord et indicateurs de performance | Moyenne |
| F07 | Détection automatique d'anomalies | Haute |
| F08 | Journaux d'audit complets | Haute |
| F09 | Gestion des campagnes de recensement | Haute |
| F10 | Export CSV des données | Moyenne |
| F11 | Interface bilingue français/arabe | Haute |
| F12 | Gestion des utilisateurs et des rôles | Haute |
| F13 | Gestion des référentiels (wilayas, communes, types) | Haute |
| F14 | Monitoring des tentatives de connexion | Moyenne |
| F15 | Sauvegarde et restauration de la base de données | Basse |

### 1.5.2 Objectifs Techniques

| ID | Objectif | Détail |
|----|----------|--------|
| T01 | Architecture modulaire et scalable | Backend FastAPI modulaire, conteneurisation Docker |
| T02 | Base de données spatiale | PostgreSQL + PostGIS avec indexation spatiale |
| T03 | API RESTful documentée | Routes standardisées, codes HTTP appropriés |
| T04 | Authentification sécurisée | JWT (access + refresh tokens), httpOnly cookies, bcrypt |
| T05 | Contrôle d'accès RBAC | 4 rôles, permissions territorialisées (national/wilaya/commune) |
| T06 | Performance optimisée | Pagination, indexation, mise en cache Redis, rate limiting |
| T07 | Interface SPA réactive | JavaScript vanilla, chargement asynchrone, hash routing |
| T08 | Bilinguisme dynamique | Système d'i18n avec bascule en temps réel FR/AR |
| T09 | Sécurité renforcée | HTTPS, HSTS, CSP, rate limiting, validation Pydantic |
| T10 | Déploiement conteneurisé | Docker Compose, nginx reverse proxy, health checks |
| T11 | Tests automatisés | Pytest (backend), tests d'intégration API |
| T12 | Sauvegarde automatisée | Backup quotidien PostgreSQL (cron Docker) |

---

# Chapitre 2 : Organisation du Projet

## 2.1 Structure Globale des Équipes

Le projet a été organisé selon une structure matricielle combinant spécialisation technique et domaines fonctionnels :

```
├── Chef de Projet (coordination générale)
├── Sous-groupe 1 : Authentification & Sécurité (SG-Auth)
│   ├── Responsable : Architecture JWT, RBAC
│   ├── Membres : 3-4 développeurs
├── Sous-groupe 2 : Données & Persistance (SG-Core)
│   ├── Responsable : Modèle de données, migrations
│   ├── Membres : 2-3 développeurs
├── Sous-groupe 3 : API Métier (SG-API)
│   ├── Responsable : Routes, services, validation
│   ├── Membres : 4-5 développeurs
├── Sous-groupe 4 : Interface Utilisateur (SG-Front)
│   ├── Responsable : Composants SPA, i18n, CSS
│   ├── Membres : 4-5 développeurs
├── Sous-groupe 5 : Système d'Information Géographique (SG-SIG)
│   ├── Responsable : Leaflet, GeoJSON, spatial
│   ├── Membres : 2-3 développeurs
├── Sous-groupe 6 : Assistant de Recensement (SG-Wizard)
│   ├── Responsable : Wizard multi-étapes, formulaires
│   ├── Membres : 3-4 développeurs
├── Sous-groupe 7 : Monitoring & Qualité (SG-Monitoring)
│   ├── Responsable : Audit, anomalies, dashboard
│   ├── Membres : 2-3 développeurs
├── Sous-groupe 8 : Infrastructure & Déploiement (SG-Infra)
│   ├── Responsable : Docker, CI/CD, sécurité
│   ├── Membres : 2-3 développeurs
```

**Effectif total estimé :** 25-30 personnes

## 2.2 Rôles et Responsabilités des Sous-Groupes

### SG-Auth — Authentification et Sécurité

| Responsabilité | Détail |
|----------------|--------|
| Implémentation JWT | Génération, validation, refresh token |
| Gestion des sessions | Sessions utilisateurs, rotation des tokens |
| RBAC | Définition des rôles, permissions, décorateurs |
| Territorialisation | Filtrage des données par wilaya/commune |
| Rate limiting | Limitation des requêtes par endpoint |
| Politique de sécurité | HSTS, CSP, CORS, headers de sécurité |

### SG-Core — Données et Persistance

| Responsabilité | Détail |
|----------------|--------|
| Modèle de données | Conception des entités et relations |
| Base de données | PostgreSQL/PostGIS, indexation, migrations Alembic |
| Référentiels | Import des wilayas, communes, nomenclatures |
| Optimisation | Requêtes spatiales, pagination, cache |

### SG-API — API Métier

| Responsabilité | Détail |
|----------------|--------|
| Routes REST | CRUD complet pour toutes les entités |
| Services métier | Logique applicative pour chaque domaine |
| Validation | Schémas Pydantic, validation des entrées |
| Workflow | Transitions d'état des dossiers |
| Export | Génération de fichiers CSV |

### SG-Front — Interface Utilisateur

| Responsabilité | Détail |
|----------------|--------|
| Architecture SPA | Routeur hash-based, chargement de pages |
| Composants UI | Tableaux, formulaires, modales, notifications |
| i18n | Système de traduction FR/AR, bascule dynamique |
| CSS responsive | Adaptation mobile/desktop, support RTL |
| Pages fonctionnelles | 17 pages de l'application |

### SG-SIG — Système d'Information Géographique

| Responsabilité | Détail |
|----------------|--------|
| Carte interactive | Intégration Leaflet.js, couches vectorielles |
| Données spatiales | GeoJSON, coordonnées, géométries PostGIS |
| Popups et marqueurs | Affichage des informations au clic |
| Navigation contextuelle | Liers entre la carte et les pages métier |
| Filtres spatiaux | Requêtes par bounding box, wilaya, commune |

### SG-Wizard — Assistant de Recensement

| Responsabilité | Détail |
|----------------|--------|
| Moteur de wizard | Navigation multi-étapes, état global |
| 10 étapes | Identification → Superficies → Cultures → Élevage → Équipements → Eau → Financement → Assurances → Environnement → Validation |
| Formulaires dynamiques | Génération à partir des schémas |
| Sauvegarde progressive | Données persistées à chaque étape |
| Validation cross-étape | Cohérence des données entre sections |

### SG-Monitoring — Monitoring et Qualité

| Responsabilité | Détail |
|----------------|--------|
| Journal d'audit | Enregistrement de toutes les opérations CRUD |
| Détection d'anomalies | Règles de validation avancées, alertes |
| Tableau de bord | KPI, graphiques, statistiques |
| Monitoring connexions | Tentatives échouées, activités suspectes |
| Rapports | Génération de rapports de recensement |

### SG-Infra — Infrastructure et Déploiement

| Responsabilité | Détail |
|----------------|--------|
| Conteneurisation | Docker, Docker Compose (dev + prod) |
| Reverse proxy | Configuration nginx (HTTPS, proxy API) |
| SSL/TLS | Certificats auto-signés (dev) / Let's Encrypt (prod) |
| Sauvegarde | Backup automatisé de la base de données |
| Health checks | Surveillance des services |
| Ordonnancement | Dépendances entre conteneurs, démarrage séquentiel |

## 2.3 Modèle de Collaboration (Flux de Communication)

### 2.3.1 Flux de Travail

```
[Spécification] → [Découpage en tâches] → [Développement] → [Revue de code] → [Intégration] → [Tests] → [Déploiement]
```

1. **Spécification** : Réunions hebdomadaires pour définir les priorités
2. **Découpage** : Les fonctionnalités sont découpées en tâches atomiques
3. **Développement** : Chaque sous-groupe implémente dans sa branche
4. **Revue de code** : Validation croisée entre sous-groupes
5. **Intégration** : Merge dans la branche principale après validation
6. **Tests** : Tests API (Pytest) + tests manuels frontend
7. **Déploiement** : Docker Compose, vérification des health checks

### 2.3.2 Points d'Intégration

| Fréquence | Événement | Participants |
|-----------|-----------|--------------|
| Quotidien | Stand-up matinal (15 min) | Tous les sous-groupes |
| Hebdomadaire | Réunion de synchronisation (1h) | Chefs de sous-groupes |
| Bi-hebdomadaire | Démo / revue de sprint | Équipe complète |
| Mensuel | Rétrospective et planification | Équipe complète |

### 2.3.3 Flux de Communication Technique

```
SG-Front ◄──── API REST ────► SG-API ◄──── Schémas ────► SG-Core
   │                              │
   │                              │
   ▼                              ▼
SG-SIG ◄──── GeoJSON ────►  SG-Wizard ◄──── Workflow ────► SG-Monitoring
                                       │
                                       ▼
                                  SG-Auth (RBAC partout)
                                       │
                                       ▼
                                  SG-Infra (tout le monde)
```

## 2.4 Outils de Développement et de Collaboration

### 2.4.1 Outils de Développement

| Outil | Version | Utilisation |
|-------|---------|-------------|
| Python | 3.11+ | Langage backend |
| FastAPI | 0.111+ | Framework REST |
| SQLAlchemy | 2.0+ | ORM PostgreSQL |
| Alembic | 1.13+ | Migrations de base de données |
| Pydantic | 2.x | Validation des données (schemas) |
| PyJWT | 2.8+ | Tokens JWT |
| Passlib | 1.7.4+ | Hachage des mots de passe (bcrypt) |
| GeoAlchemy2 | — | Extension spatiale SQLAlchemy |
| PostgreSQL | 16 | Base de données relationnelle |
| PostGIS | 3.4 | Extension spatiale PostgreSQL |
| Redis | 7 | Cache, sessions, rate limiting |
| JavaScript | ES6+ | Langage frontend |
| Leaflet.js | — | Bibliothèque SIG interactive |
| Font Awesome | 6 | Icônes UI |
| Nginx | 1.25 | Serveur HTTP, reverse proxy, HTTPS |
| Docker | — | Conteneurisation |
| Docker Compose | — | Orchestration multi-conteneurs |

### 2.4.2 Outils de Collaboration

| Outil | Utilisation |
|-------|-------------|
| Git | Gestion de versions, branches par fonctionnalité |
| GitHub / GitLab | Hébergement du code, PR, issues |
| Discord / Slack | Communication quotidienne |
| Jira / Trello | Gestion de projet, tickets |
| Figma | Maquettes d'interface |
| Notion / Confluence | Documentation partagée |
| Postman | Tests d'API manuels |

### 2.4.3 Environnement de Développement

```
Machine hôte (Windows/Linux/Mac)
        │
        ▼
Docker Compose (environnement isolé)
        │
        ├── backend (FastAPI, port 8000)
        │   └── Volume monté : hot-reload
        ├── frontend (nginx, ports 80 + 443)
        │   └── Volume monté : fichiers statiques
        ├── db (PostgreSQL + PostGIS, port 5433)
        │   └── Volume persistant : pgdata
        └── redis (cache, port interne)
```

## 2.5 Vision Globale de la Plateforme

### 2.5.1 Architecture Générale

```
                    ┌──────────────────────────────────────────────┐
                    │              Client Web (SPA)                │
                    │  master.html → pages/*.html → JS → i18n     │
                    └───────────────────┬──────────────────────────┘
                                        │ HTTPS (443)
                                        ▼
                    ┌──────────────────────────────────────────────┐
                    │         Nginx (Reverse Proxy)                │
                    │  Proxy API : /api/* → backend:8000          │
                    │  Static files : /* → /usr/share/nginx/html  │
                    └───────────────────┬──────────────────────────┘
                                        │ HTTP (8000)
                                        ▼
                    ┌──────────────────────────────────────────────┐
                    │           Backend (FastAPI)                  │
                    │  Auth → RBAC → Routers → Services → Models  │
                    └──────┬──────────────────────┬────────────────┘
                           │                      │
                           ▼                      ▼
                    ┌──────────────┐    ┌──────────────────┐
                    │  PostgreSQL  │    │  Redis (Cache)   │
                    │  + PostGIS   │    │  + Sessions      │
                    └──────────────┘    └──────────────────┘
```

### 2.5.2 Stack Technologique (Récapitulatif)

```
┌─────────────────────────────────────────────────────────────┐
│                     FRONTEND (SPA)                          │
│  HTML5 │ CSS3 │ JavaScript ES6+ │ Leaflet.js │ FontAwesome │
│  Master Page + 17 pages fragment + 22 JS modules + 2 CSS   │
├─────────────────────────────────────────────────────────────┤
│                       API (REST)                            │
│                 HTTPS │ JSON │ GeoJSON                       │
├─────────────────────────────────────────────────────────────┤
│                     BACKEND (FastAPI)                       │
│  Python 3.11+ │ SQLAlchemy 2.0 │ Pydantic │ PyJWT │ bcrypt │
│  ~200 fichiers : models, routers, schemas, services          │
├─────────────────────────────────────────────────────────────┤
│                   BASE DE DONNÉES                           │
│  PostgreSQL 16 + PostGIS 3.4 │ 80+ tables │ Indexes spatiaux│
├─────────────────────────────────────────────────────────────┤
│                    CACHE & SESSIONS                         │
│                    Redis 7 (Alpine)                          │
├─────────────────────────────────────────────────────────────┤
│               INFRASTRUCTURE (Docker)                       │
│  4 conteneurs : backend │ frontend (nginx) │ db │ redis     │
│  Docker Compose (dev) + Docker Compose (prod)               │
│  Sauvegarde automatique (cron)                              │
└─────────────────────────────────────────────────────────────┘
```

### 2.5.3 Modules Fonctionnels

```
Plateforme de Recensement Agricole
│
├── Module Authentification (SG-Auth)
│   ├── Login / Logout / Register
│   ├── JWT (access + refresh tokens)
│   ├── Gestion des sessions
│   ├── Profil utilisateur
│   └── Changement de mot de passe
│
├── Module Exploitants (SG-API / SG-Front)
│   ├── CRUD exploitants
│   ├── Recherche et filtres
│   └── Export CSV
│
├── Module Exploitations (SG-API / SG-Front / SG-SIG)
│   ├── CRUD exploitations (avec géolocalisation)
│   ├── Gestion des blocs parcellaires
│   ├── Accessibilité et sources d'énergie
│   └── Visualisation SIG
│
├── Module Campagnes (SG-API / SG-Front)
│   ├── CRUD campagnes
│   ├── Affectation territoriale
│   └── Statuts et planning
│
├── Module Recensement / Wizard (SG-Wizard)
│   ├── 10 étapes de saisie
│   ├── Sauvegarde progressive
│   ├── Validation cross-étape
│   └── Workflow de validation
│
├── Module SIG (SG-SIG)
│   ├── Carte interactive Leaflet
│   ├── Couches : wilayas, communes, exploitations
│   ├── Popups contextuels
│   └── Navigation contextuelle (carte → données)
│
├── Module Monitoring (SG-Monitoring)
│   ├── Tableau de bord KPI
│   ├── Journaux d'audit
│   ├── Détection d'anomalies
│   └── Surveillance des connexions
│
├── Module Administration (SG-Auth / SG-Front)
│   ├── Gestion des utilisateurs et rôles
│   ├── Gestion des territoires
│   ├── Référentiels (wilayas, communes, types...)
│   └── Sauvegarde BDD
│
└── Module Infrastructure (SG-Infra)
    ├── Conteneurisation Docker
    ├── Reverse proxy nginx
    ├── SSL/TLS
    ├── Health checks
    └── Backup automatisé
```

### 2.5.4 Métriques et Statistiques du Projet

| Métrique | Valeur |
|----------|--------|
| Fichiers backend (Python) | ~200 |
| Fichiers frontend | ~85 |
| Pages SPA | 17 |
| Modules JS | 22 |
| Tables PostgreSQL | 80+ |
| Routes API | 200+ |
| Rôles utilisateurs | 4 |
| Langues supportées | 2 (FR, AR) |
| Conteneurs Docker | 4 |
| Fichiers SQL de schéma | 18 |
| Lignes CSS | ~5840 |
| Tests unitaires / intégration | Pytest |

---

*Document généré le 9 Mai 2026*
*Plateforme de Recensement Agricole National v4.0*
