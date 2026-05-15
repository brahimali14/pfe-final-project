# Diagramme de Cas d'Utilisation — Plateforme de Recensement Agricole

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {
  'actorBorder': '#2c3e50', 'actorTextColor': '#2c3e50',
  'primaryBorderColor': '#2980b9', 'primaryColor': '#ebf5fb',
  'lineColor': '#7f8c8d', 'tertiaryColor': '#f8f9fa'
}}}%%

graph TB

    %% ── STYLES ──
    classDef actor fill:#e8eaf6,stroke:#283593,stroke-width:2px,color:#1a237e,font-weight:bold,font-size:13px
    classDef system fill:#fff,stroke:#546e7a,stroke-width:1px,color:#37474f,font-size:11px
    classDef uc fill:#e3f2fd,stroke:#1565c0,stroke-width:1px,color:#0d47a1,font-size:11px
    classDef title fill:#eceff1,stroke:#78909c,stroke-width:2px,color:#263238,font-weight:bold,font-size:13px

    %% ── ACTEURS ──
    Admin(("Administrateur<br/>National"))
    Superv(("Superviseur<br/>Multi-Wilaya"))
    Control(("Contrôleur<br/>Wilaya"))
    Agent(("Agent de Terrain<br/>Commune"))
    Visitor(("Visiteur<br/>(non connecté)"))

    %% ── MODULE 1: AUTH ──
    subgraph AUTH[🔐 Authentification]
        A1(S'authentifier):::uc
        A2(Réinitialiser mot de passe):::uc
        A3(Se déconnecter):::uc
        A4(Modifier son profil):::uc
        A5(Refresh JWT):::uc
    end

    %% ── MODULE 2: EXPLOITANTS ──
    subgraph EXP[👤 Gestion des Exploitants]
        E1(Créer un exploitant):::uc
        E2(Consulter la liste):::uc
        E3(Voir les détails):::uc
        E4(Modifier un exploitant):::uc
        E5(Supprimer un exploitant):::uc
        E6(Rechercher / filtrer):::uc
        E7(Exporter CSV):::uc
    end

    %% ── MODULE 3: EXPLOITATIONS ──
    subgraph EXP2[🏘️ Gestion des Exploitations]
        X1(Créer avec géolocalisation):::uc
        X2(Consulter la liste):::uc
        X3(Voir les détails):::uc
        X4(Modifier):::uc
        X5(Supprimer):::uc
        X6(Filtrer par wilaya/commune):::uc
        X7(Gérer les blocs parcellaires):::uc
        X8(Gérer accessibilité / énergie):::uc
        X9(Visualiser l'exploitant lié):::uc
        X10(Exporter CSV):::uc
    end

    %% ── MODULE 4: WIZARD ──
    subgraph WIZ[📋 Recensement — Wizard 10 étapes]
        W1(Créer un dossier):::uc
        W2(Identification):::uc
        W3(Superficies):::uc
        W4(Cultures et Arbres):::uc
        W5(Élevage):::uc
        W6(Équipements):::uc
        W7(Ressources en Eau):::uc
        W8(Financement):::uc
        W9(Assurances):::uc
        W10(Environnement):::uc
        W11(Validation finale):::uc
        W12(Soumettre pour contrôle):::uc
    end

    %% ── MODULE 5: WORKFLOW ──
    subgraph WF[✅ Workflow de Validation]
        F1(Réviser un dossier):::uc
        F2(Approuver):::uc
        F3(Rejeter avec motif):::uc
        F4(Demander correction):::uc
        F5(Validation groupée):::uc
    end

    %% ── MODULE 6: SIG ──
    subgraph SIG[🗺️ SIG — Carte Interactive]
        S1(Afficher la carte Leaflet):::uc
        S2(Consulter les couches):::uc
        S3(Voir exploitations GeoJSON):::uc
        S4(Popups d'information):::uc
        S5(Naviguer fiche → données):::uc
        S6(Filtrer par wilaya/commune):::uc
    end

    %% ── MODULE 7: CAMPAGNES ──
    subgraph CAMP[📅 Gestion des Campagnes]
        C1(Créer une campagne):::uc
        C2(Modifier):::uc
        C3(Consulter):::uc
        C4(Affecter des wilayas):::uc
        C5(Clôturer):::uc
    end

    %% ── MODULE 8: MONITORING ──
    subgraph MONIT[📊 Monitoring & Audit]
        M1(Tableau de bord KPI):::uc
        M2(Statistiques par wilaya):::uc
        M3(Journaux d'audit):::uc
        M4(Détection d'anomalies):::uc
        M5(Signaler une anomalie):::uc
        M6(Réviser / clôturer anomalie):::uc
        M7(Monitoring connexions):::uc
        M8(Rapports de recensement):::uc
    end

    %% ── MODULE 9: ADMIN ──
    subgraph ADM[⚙️ Administration]
        D1(Gérer utilisateurs CRUD):::uc
        D2(Assigner un rôle):::uc
        D3(Affecter un territoire):::uc
        D4(Gérer permissions):::uc
        D5(Gérer référentiels):::uc
        D6(Sauvegarder BDD):::uc
        D7(Restaurer BDD):::uc
        D8(Inscrire un utilisateur):::uc
    end

    %% ══════════════════════════════════════════════════════════
    %%  RELATIONS ACTEURS → CAS D'UTILISATION
    %% ══════════════════════════════════════════════════════════

    %% ── VISITEUR ──
    Visitor --> A1 & A2

    %% ── AGENT DE TERRAIN ──
    Agent --> A1 & A3 & A4
    Agent --> E1 & E2 & E3 & E4 & E5 & E6
    Agent --> X1 & X2 & X3 & X4 & X5 & X6 & X7 & X8 & X9
    Agent --> W1 & W2 & W3 & W4 & W5 & W6 & W7 & W8 & W9 & W10 & W11 & W12
    Agent --> S1 & S2 & S3 & S4 & S5

    %% ── CONTRÔLEUR ──
    Control --> F1 & F2 & F3 & F4
    Control --> S6 & M1 & M5
    Control --> E7 & X10

    %% ── SUPERVISEUR ──
    Superv --> F5
    Superv --> C1 & C2 & C3 & C4 & C5
    Superv --> M2 & M3 & M4 & M6 & M7 & M8

    %% ── ADMINISTRATEUR ──
    Admin --> D1 & D2 & D3 & D4 & D5 & D6 & D7 & D8
    Admin --> A5

    %% ── ACTOR CLASS ──
    class Admin,Superv,Control,Agent,Visitor actor
```

---

# Tableau Récapitulatif — 9 Modules, 55 Cas d'Utilisation

## 🔐 Module 1 — Authentification
| Code | Cas | Acteurs |
|------|-----|---------|
| A1 | S'authentifier (email + mot de passe) | Tous sauf Admin (déjà connecté) |
| A2 | Réinitialiser le mot de passe | Visiteur |
| A3 | Se déconnecter | Agent, Contrôleur, Superviseur, Admin |
| A4 | Modifier son profil | Agent |
| A5 | Refresh JWT | Admin |

## 👤 Module 2 — Gestion des Exploitants
| Code | Cas | Acteurs |
|------|-----|---------|
| E1 | Créer un exploitant | Agent |
| E2 | Consulter la liste | Agent |
| E3 | Voir les détails | Agent |
| E4 | Modifier | Agent |
| E5 | Supprimer | Agent |
| E6 | Rechercher / filtrer | Agent |
| E7 | Exporter CSV | Contrôleur |

## 🏘️ Module 3 — Gestion des Exploitations
| Code | Cas | Acteurs |
|------|-----|---------|
| X1 | Créer avec géolocalisation | Agent |
| X2 | Consulter la liste | Agent |
| X3 | Voir les détails | Agent |
| X4 | Modifier | Agent |
| X5 | Supprimer | Agent |
| X6 | Filtrer par wilaya/commune | Agent |
| X7 | Gérer les blocs parcellaires (CRUD) | Agent |
| X8 | Gérer accessibilité et sources d'énergie | Agent |
| X9 | Visualiser l'exploitant lié | Agent |
| X10 | Exporter CSV | Contrôleur |

## 📋 Module 4 — Recensement (Wizard 10 étapes)
| Code | Cas |
|------|-----|
| W1 | Créer un dossier |
| W2 | Étape 1 — Identification |
| W3 | Étape 2 — Superficies (bâties / non bâties) |
| W4 | Étape 3 — Cultures et Arbres |
| W5 | Étape 4 — Élevage (cheptel, bovins, aviculture, apiculture) |
| W6 | Étape 5 — Équipements (bâtiments, matériels, main-d'œuvre) |
| W7 | Étape 6 — Ressources en Eau (ouvrages, irrigation, intrants) |
| W8 | Étape 7 — Financement (crédits bancaires, soutiens publics) |
| W9 | Étape 8 — Assurances agricoles |
| W10 | Étape 9 — Environnement (établissements, écoulement, marchés) |
| W11 | Étape 10 — Validation finale |
| W12 | Soumettre le dossier pour contrôle |

*Tous les cas du Wizard sont utilisés par l'Agent de Terrain*

## ✅ Module 5 — Workflow de Validation
| Code | Cas | Acteurs |
|------|-----|---------|
| F1 | Réviser un dossier | Contrôleur |
| F2 | Approuver un dossier | Contrôleur |
| F3 | Rejeter avec motif | Contrôleur |
| F4 | Demander des corrections | Contrôleur |
| F5 | Validation groupée (lot) | Superviseur |

## 🗺️ Module 6 — SIG Carte Interactive
| Code | Cas | Acteurs |
|------|-----|---------|
| S1 | Afficher la carte Leaflet | Agent |
| S2 | Consulter les couches (wilayas, communes) | Agent |
| S3 | Voir les exploitations (GeoJSON) | Agent |
| S4 | Popups d'information contextuels | Agent |
| S5 | Naviguer de la carte vers la fiche | Agent |
| S6 | Filtrer par wilaya / commune | Contrôleur |

## 📅 Module 7 — Gestion des Campagnes
| Code | Cas | Acteurs |
|------|-----|---------|
| C1 | Créer une campagne | Superviseur |
| C2 | Modifier une campagne | Superviseur |
| C3 | Consulter les campagnes | Superviseur |
| C4 | Affecter des wilayas à une campagne | Superviseur |
| C5 | Clôturer une campagne | Superviseur |

## 📊 Module 8 — Monitoring & Audit
| Code | Cas | Acteurs |
|------|-----|---------|
| M1 | Tableau de bord KPI | Contrôleur |
| M2 | Statistiques par wilaya | Superviseur |
| M3 | Journaux d'audit | Superviseur |
| M4 | Détection automatique d'anomalies | Superviseur |
| M5 | Signaler une anomalie | Contrôleur |
| M6 | Réviser / clôturer une anomalie | Superviseur |
| M7 | Monitoring des tentatives de connexion | Superviseur |
| M8 | Rapports de recensement | Superviseur |

## ⚙️ Module 9 — Administration
| Code | Cas | Acteurs |
|------|-----|---------|
| D1 | Gérer les utilisateurs (CRUD) | Admin |
| D2 | Assigner un rôle | Admin |
| D3 | Affecter un territoire (wilaya/commune) | Admin |
| D4 | Gérer les permissions spécifiques | Admin |
| D5 | Gérer les référentiels | Admin |
| D6 | Sauvegarder la base de données | Admin |
| D7 | Restaurer la base de données | Admin |
| D8 | Inscrire un nouvel utilisateur (register) | Admin |

---

**Récapitulatif : 55 cas d'utilisation · 9 modules · 5 acteurs**
