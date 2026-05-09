"""initial schema: create all tables and seed reference data

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-03-19 00:00:00.000000

Deployment workflow
───────────────────
  Fresh DB (no existing tables):
      alembic upgrade head

  Existing DB built from raw SQL scripts (geom already on wilayas/communes):
      alembic stamp head

  Existing DB from raw SQL but geom NOT yet applied to wilayas/communes:
      alembic stamp 0001_initial_schema
      alembic upgrade head

Commune seeding
───────────────
  Communes are loaded at migration time from:
      database/GeoJSON/communes.json  (relative to the repo root)

  If the file is absent the migration still succeeds but communes will be
  empty – run seed_data.py or import the GeoJSON separately afterwards.
"""

import json
import os
import re
from typing import Optional, Sequence, Union

from alembic import op

revision: str = "0001_initial_schema"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# ── COMMUNE SEEDING HELPER ────────────────────────────────────────────────────

def _build_communes_insert_sql() -> Optional[str]:
    """Read communes.json and return a ready-to-execute INSERT SQL string.

    The GeoJSON file is located at  <repo_root>/database/GeoJSON/communes.json.
    This migration lives at        <repo_root>/backend/alembic/versions/.
    Three ``..`` steps climb back to the repo root.

    Returns None (and prints a warning) when the file cannot be found so that
    the migration still succeeds on environments that do not have the GeoJSON
    checked out (e.g. CI pipelines that only need schema, not data).
    """
    migration_dir = os.path.dirname(os.path.abspath(__file__))
    geojson_path = os.path.abspath(
        os.path.join(migration_dir, "..", "..", "..", "database", "GeoJSON", "communes.json")
    )

    if not os.path.exists(geojson_path):
        print(
            f"[WARN] communes.json not found at {geojson_path}; "
            "communes table will be empty – seed manually if needed."
        )
        return None

    with open(geojson_path, encoding="utf-8") as f:
        data = json.load(f)

    communes: list[tuple[str, str, Optional[str]]] = []
    seen: set[tuple[str, str]] = set()

    for feat in data.get("features", []):
        props = feat.get("properties", {})
        gid1 = props.get("GID_1", "")
        nom_fr = props.get("NAME_2", "").strip()
        nom_ar_raw = props.get("NL_NAME_2", "").strip()
        nom_ar: Optional[str] = None if nom_ar_raw in ("NA", "") else nom_ar_raw

        # Extract numeric wilaya code from GID_1 like "DZA.7_1" → "07"
        m = re.search(r"\.(\d+)_", gid1)
        if not m or not nom_fr:
            continue

        wilaya_code = str(int(m.group(1))).zfill(2)
        key = (wilaya_code, nom_fr.lower())
        if key in seen:
            continue
        seen.add(key)
        communes.append((wilaya_code, nom_fr, nom_ar))

    if not communes:
        return None

    # Build VALUES rows with proper SQL escaping
    rows: list[str] = []
    for wilaya_code, nom_fr, nom_ar in sorted(communes, key=lambda r: (r[0], r[1])):
        wc = wilaya_code.replace("'", "''")
        nf = nom_fr.replace("'", "''")
        if nom_ar is not None:
            na_sql = "'" + nom_ar.replace("'", "''") + "'"
        else:
            na_sql = "NULL"
        rows.append(f"('{wc}','{nf}',{na_sql})")

    values_clause = ",\n            ".join(rows)

    return f"""
        INSERT INTO communes (wilaya_id, nom_fr, nom_ar)
        SELECT w.id, v.nom_fr, v.nom_ar
        FROM (VALUES
            {values_clause}
        ) AS v(wilaya_code, nom_fr, nom_ar)
        JOIN wilayas w ON w.code = v.wilaya_code
        WHERE NOT EXISTS (SELECT 1 FROM communes LIMIT 1)
    """


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")

    # ── AUTH ─────────────────────────────────────────────────────────────────
    op.execute("""
        CREATE TABLE IF NOT EXISTS roles (
            id SERIAL PRIMARY KEY,
            name VARCHAR(50) UNIQUE NOT NULL,
            description_fr VARCHAR(150),
            description_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(100) NOT NULL,
            nom_ar VARCHAR(100),
            prenom_fr VARCHAR(100) NOT NULL,
            prenom_ar VARCHAR(100),
            email VARCHAR(150) UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            tel VARCHAR(30),
            status BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS user_sessions (
            id VARCHAR(36) PRIMARY KEY,
            user_id INT NOT NULL,
            refresh_token_hash VARCHAR(128) UNIQUE NOT NULL,
            refresh_token_expires_at TIMESTAMP NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
            last_used_at TIMESTAMP,
            revoked_at TIMESTAMP,
            ip_address VARCHAR(64),
            user_agent TEXT,
            device_name VARCHAR(150),
            is_active BOOLEAN DEFAULT TRUE NOT NULL,
            CONSTRAINT fk_session_user FOREIGN KEY(user_id)
                REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS password_reset_tokens (
            id VARCHAR(36) PRIMARY KEY,
            user_id INT NOT NULL,
            token_hash VARCHAR(128) UNIQUE NOT NULL,
            expires_at TIMESTAMP NOT NULL,
            used_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
            ip_address VARCHAR(64),
            CONSTRAINT fk_password_reset_user FOREIGN KEY(user_id)
                REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS user_roles (
            user_id INT NOT NULL,
            role_id INT NOT NULL,
            PRIMARY KEY (user_id, role_id),
            CONSTRAINT fk_user FOREIGN KEY(user_id)
                REFERENCES users(id) ON DELETE CASCADE,
            CONSTRAINT fk_role FOREIGN KEY(role_id)
                REFERENCES roles(id) ON DELETE CASCADE
        )
    """)

    # ── GEOGRAPHY (no geom columns – added by migration 20260319_01) ─────────
    op.execute("""
        CREATE TABLE IF NOT EXISTS wilayas (
            id SERIAL PRIMARY KEY,
            code VARCHAR(10) UNIQUE NOT NULL,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS communes (
            id SERIAL PRIMARY KEY,
            wilaya_id INT NOT NULL,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150),
            CONSTRAINT fk_commune_wilaya FOREIGN KEY (wilaya_id)
                REFERENCES wilayas(id) ON DELETE CASCADE
        )
    """)

    # ── REFERENCE TABLES ─────────────────────────────────────────────────────
    op.execute("""
        CREATE TABLE IF NOT EXISTS niveau_instruction (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(100) NOT NULL,
            nom_ar VARCHAR(100)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS formation_agricole (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(100) NOT NULL,
            nom_ar VARCHAR(100)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS statut_juridique (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_accessibilite (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS mode_exploitation (
            id INT PRIMARY KEY,
            nom_fr VARCHAR(200) NOT NULL,
            nom_ar VARCHAR(200)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS statut_terre (
            id INT PRIMARY KEY,
            nom_fr VARCHAR(200) NOT NULL,
            nom_ar VARCHAR(200)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_superficie (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150),
            categorie VARCHAR(50)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS source_energie_type (
            id INT PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS categorie_culture (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_culture (
            id SERIAL PRIMARY KEY,
            categorie_id INT NOT NULL,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150),
            CONSTRAINT fk_type_culture_categorie FOREIGN KEY (categorie_id)
                REFERENCES categorie_culture(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_arbre (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_animal (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS categorie_bovin (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_aviculture (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_ruche (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS categorie_batiment (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_batiment (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150),
            categorie_id INT,
            CONSTRAINT fk_type_batiment_categorie FOREIGN KEY (categorie_id)
                REFERENCES categorie_batiment(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_materiel (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_ouvrage_eau (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150),
            categorie VARCHAR(50)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS mode_irrigation (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS mode_stockage_eau (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_travail (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150),
            categorie VARCHAR(50)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_temps_travail (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(50),
            nom_ar VARCHAR(50)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS sexe (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(20),
            nom_ar VARCHAR(20)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_assurance (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(50),
            nom_ar VARCHAR(50)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS nature_exploitant (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(50),
            nom_ar VARCHAR(50)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_activite (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(100),
            nom_ar VARCHAR(100)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_telephone (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(50),
            nom_ar VARCHAR(50)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS recensement_status (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(50),
            nom_ar VARCHAR(50)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_financement (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150),
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_credit_bancaire (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150),
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_soutien_public (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150),
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_assurance_agricole (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150),
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_etablissement_proximite (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150),
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_ecoulement (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150),
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_marche (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150),
            nom_ar VARCHAR(150)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS type_organisation_agricole (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150),
            nom_ar VARCHAR(150)
        )
    """)

    # ── EXPLOITANTS ───────────────────────────────────────────────────────────
    op.execute("""
        CREATE TABLE IF NOT EXISTS exploitants (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150),
            nom_ar VARCHAR(150),
            prenom_fr VARCHAR(150),
            prenom_ar VARCHAR(150),
            sexe_id INT,
            date_naissance DATE,
            nin VARCHAR(50),
            nis VARCHAR(50),
            telephone VARCHAR(30),
            email VARCHAR(150),
            adresse_fr TEXT,
            adresse_ar TEXT,
            niveau_instruction_id INT,
            formation_agricole_id INT,
            inscrit_chambre_agri BOOLEAN,
            inscrit_chambre_peche BOOLEAN,
            inscrit_union_paysans BOOLEAN,
            inscrit_chambre_artisanat BOOLEAN,
            inscrit_chambre_commerce BOOLEAN,
            beneficie_dispositif_social BOOLEAN,
            type_assurance_id INT,
            num_securite_sociale VARCHAR(50),
            issu_famille_agricole BOOLEAN,
            est_exploitant_principal BOOLEAN,
            nb_coexploitants INT,
            nature_exploitant_id INT,
            FOREIGN KEY(sexe_id) REFERENCES sexe(id),
            FOREIGN KEY(niveau_instruction_id) REFERENCES niveau_instruction(id),
            FOREIGN KEY(formation_agricole_id) REFERENCES formation_agricole(id),
            FOREIGN KEY(type_assurance_id) REFERENCES type_assurance(id),
            FOREIGN KEY(nature_exploitant_id) REFERENCES nature_exploitant(id)
        )
    """)

    # ── EXPLOITATIONS ─────────────────────────────────────────────────────────
    op.execute("""
        CREATE TABLE IF NOT EXISTS exploitations (
            id SERIAL PRIMARY KEY,
            exploitant_id INT NOT NULL,
            commune_id INT NOT NULL,
            nom_exploitation_fr VARCHAR(200),
            nom_exploitation_ar VARCHAR(200),
            district_fr VARCHAR(150),
            district_ar VARCHAR(150),
            statut_juridique_id INT,
            latitude DECIMAL(10,7),
            longitude DECIMAL(10,7),
            geom GEOMETRY(Point,4326),
            activite_exploitation_id INT,
            acces_reseau_electrique BOOLEAN,
            acces_reseau_telephonique BOOLEAN,
            type_telephone_id INT,
            acces_internet BOOLEAN,
            internet_agri BOOLEAN,
            eac_concession BOOLEAN,
            nb_exploitants_eac INT,
            logement_occupant BOOLEAN,
            nb_menages INT,
            superficie_batie DECIMAL(12,2),
            superficie_non_batie DECIMAL(12,2),
            CONSTRAINT fk_exploitation_exploitant FOREIGN KEY(exploitant_id)
                REFERENCES exploitants(id),
            CONSTRAINT fk_exploitation_commune FOREIGN KEY(commune_id)
                REFERENCES communes(id),
            CONSTRAINT fk_exploitation_statut FOREIGN KEY(statut_juridique_id)
                REFERENCES statut_juridique(id),
            CONSTRAINT fk_exploitation_activite FOREIGN KEY(activite_exploitation_id)
                REFERENCES type_activite(id),
            CONSTRAINT fk_exploitation_telephone FOREIGN KEY(type_telephone_id)
                REFERENCES type_telephone(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS exploitation_accessibilite (
            exploitation_id INT,
            accessibilite_id INT,
            PRIMARY KEY (exploitation_id, accessibilite_id),
            CONSTRAINT fk_access_exploitation FOREIGN KEY(exploitation_id)
                REFERENCES exploitations(id),
            CONSTRAINT fk_access_type FOREIGN KEY(accessibilite_id)
                REFERENCES type_accessibilite(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS sources_energie (
            exploitation_id INT,
            type_source_id INT,
            PRIMARY KEY (exploitation_id, type_source_id),
            CONSTRAINT fk_source_exploitation FOREIGN KEY(exploitation_id)
                REFERENCES exploitations(id),
            CONSTRAINT fk_source_type FOREIGN KEY(type_source_id)
                REFERENCES source_energie_type(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS blocks (
            id SERIAL PRIMARY KEY,
            exploitation_id INT,
            mode_exploi_id INT,
            statut_terre_id INT,
            superficie DECIMAL(12,2),
            FOREIGN KEY(exploitation_id) REFERENCES exploitations(id),
            FOREIGN KEY(mode_exploi_id) REFERENCES mode_exploitation(id),
            FOREIGN KEY(statut_terre_id) REFERENCES statut_terre(id)
        )
    """)

    # ── RECENSEMENTS ─────────────────────────────────────────────────────────
    op.execute("""
        CREATE TABLE IF NOT EXISTS recensement_campagne (
            id SERIAL PRIMARY KEY,
            nom_fr VARCHAR(150) NOT NULL,
            nom_ar VARCHAR(150),
            annee INT NOT NULL UNIQUE,
            date_debut DATE,
            date_fin DATE
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS recensements (
            id SERIAL PRIMARY KEY,
            campagne_id INT NOT NULL,
            exploitation_id INT NOT NULL,
            recenseur_id INT,
            controleur_id INT,
            date_recensement DATE,
            date_controle DATE,
            status_id INT,
            CONSTRAINT fk_recensement_campagne FOREIGN KEY(campagne_id)
                REFERENCES recensement_campagne(id),
            CONSTRAINT fk_recensement_exploitation FOREIGN KEY(exploitation_id)
                REFERENCES exploitations(id),
            CONSTRAINT fk_recensement_recenseur FOREIGN KEY(recenseur_id)
                REFERENCES users(id),
            CONSTRAINT fk_recensement_controleur FOREIGN KEY(controleur_id)
                REFERENCES users(id),
            CONSTRAINT fk_recensement_status FOREIGN KEY(status_id)
                REFERENCES recensement_status(id),
            CONSTRAINT unique_recensement UNIQUE(campagne_id, exploitation_id)
        )
    """)

    # ── RECENSEMENT DETAIL TABLES ─────────────────────────────────────────────
    op.execute("""
        CREATE TABLE IF NOT EXISTS superficies (
            recensement_id INT,
            type_superficie_id INT,
            surface_sec DECIMAL(12,2),
            surface_irrigue DECIMAL(12,2),
            PRIMARY KEY (recensement_id, type_superficie_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_superficie_id) REFERENCES type_superficie(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS cultures (
            recensement_id INT,
            type_culture_id INT,
            surface_sec DECIMAL(12,2),
            surface_irrigue DECIMAL(12,2),
            surface_intercalaire DECIMAL(12,2),
            PRIMARY KEY (recensement_id, type_culture_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_culture_id) REFERENCES type_culture(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS arbres (
            recensement_id INT,
            type_arbre_id INT,
            nombre INT,
            PRIMARY KEY (recensement_id, type_arbre_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_arbre_id) REFERENCES type_arbre(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS cheptel (
            recensement_id INT,
            animal_type_id INT,
            nombre_total INT,
            nb_femelle INT,
            PRIMARY KEY(recensement_id, animal_type_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(animal_type_id) REFERENCES type_animal(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS bovins (
            recensement_id INT,
            categorie_bovin_id INT,
            nombre INT,
            PRIMARY KEY(recensement_id, categorie_bovin_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(categorie_bovin_id) REFERENCES categorie_bovin(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS aviculture (
            recensement_id INT,
            type_aviculture_id INT,
            nb_ponte INT,
            nb_chaire INT,
            PRIMARY KEY(recensement_id, type_aviculture_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_aviculture_id) REFERENCES type_aviculture(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS apiculture (
            recensement_id INT,
            type_ruche_id INT,
            nb_ruches_total INT,
            nb_ruches_pleine INT,
            PRIMARY KEY(recensement_id, type_ruche_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_ruche_id) REFERENCES type_ruche(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS batiments (
            recensement_id INT,
            type_batiment_id INT,
            nombre INT,
            surface DECIMAL(12,2),
            PRIMARY KEY(recensement_id, type_batiment_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_batiment_id) REFERENCES type_batiment(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS materiels (
            recensement_id INT,
            type_materiel_id INT,
            nombre INT,
            PRIMARY KEY(recensement_id, type_materiel_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_materiel_id) REFERENCES type_materiel(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS main_oeuvre (
            recensement_id INT,
            type_travail_id INT,
            sexe_id INT,
            type_temps_id INT,
            nb INT,
            PRIMARY KEY(recensement_id, type_travail_id, sexe_id, type_temps_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_travail_id) REFERENCES type_travail(id),
            FOREIGN KEY(sexe_id) REFERENCES sexe(id),
            FOREIGN KEY(type_temps_id) REFERENCES type_temps_travail(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS menage_agricole (
            recensement_id INT PRIMARY KEY,
            nb_personnes INT,
            nb_adultes INT,
            nb_enfants INT,
            FOREIGN KEY(recensement_id) REFERENCES recensements(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS ouvrages_eau (
            recensement_id INT,
            type_ouvrage_id INT,
            nombre INT,
            PRIMARY KEY(recensement_id, type_ouvrage_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_ouvrage_id) REFERENCES type_ouvrage_eau(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS irrigation (
            recensement_id INT,
            mode_irrigation_id INT,
            surface DECIMAL(12,2),
            PRIMARY KEY(recensement_id, mode_irrigation_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(mode_irrigation_id) REFERENCES mode_irrigation(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS intrants (
            recensement_id INT PRIMARY KEY,
            semences_selectionnees BOOLEAN,
            semences_certifiees BOOLEAN,
            bio BOOLEAN,
            semences_ferme BOOLEAN,
            engrais_azotes BOOLEAN,
            engrais_phosphates BOOLEAN,
            engrais_mineraux BOOLEAN,
            fumier_organique BOOLEAN,
            produits_phytosanitaires BOOLEAN,
            FOREIGN KEY(recensement_id) REFERENCES recensements(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS financements (
            recensement_id INT,
            type_financement_id INT,
            PRIMARY KEY(recensement_id, type_financement_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_financement_id) REFERENCES type_financement(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS credit_bancaire (
            recensement_id INT,
            type_credit_id INT,
            PRIMARY KEY(recensement_id, type_credit_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_credit_id) REFERENCES type_credit_bancaire(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS soutien_public (
            recensement_id INT,
            type_soutien_id INT,
            PRIMARY KEY(recensement_id, type_soutien_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_soutien_id) REFERENCES type_soutien_public(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS assurances_agricoles (
            recensement_id INT,
            type_assurance_id INT,
            PRIMARY KEY(recensement_id, type_assurance_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_assurance_id) REFERENCES type_assurance_agricole(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS etablissements_proximite (
            recensement_id INT,
            type_etablissement_id INT,
            PRIMARY KEY(recensement_id, type_etablissement_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_etablissement_id) REFERENCES type_etablissement_proximite(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS ecoulements_produits (
            recensement_id INT,
            type_ecoulement_id INT,
            PRIMARY KEY(recensement_id, type_ecoulement_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_ecoulement_id) REFERENCES type_ecoulement(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS marches_produits (
            recensement_id INT,
            type_marche_id INT,
            PRIMARY KEY(recensement_id, type_marche_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_marche_id) REFERENCES type_marche(id)
        )
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS organisations_agricoles (
            recensement_id INT,
            type_organisation_id INT,
            PRIMARY KEY(recensement_id, type_organisation_id),
            FOREIGN KEY(recensement_id) REFERENCES recensements(id),
            FOREIGN KEY(type_organisation_id) REFERENCES type_organisation_agricole(id)
        )
    """)

    # ── INDEXES (from 14-PERFORMANCE_INDEXES.sql) ────────────────────────────
    op.execute("CREATE INDEX IF NOT EXISTS idx_communes_wilaya ON communes(wilaya_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_exploitations_geom ON exploitations USING GIST (geom)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_user_sessions_user_id ON user_sessions(user_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_user_sessions_is_active ON user_sessions(is_active)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_password_reset_tokens_user_id ON password_reset_tokens(user_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_password_reset_tokens_expires_at ON password_reset_tokens(expires_at)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_exploitants_nin ON exploitants(nin)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_exploitants_nis ON exploitants(nis)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_exploitants_sexe_id ON exploitants(sexe_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_exploitants_niveau_instruction_id ON exploitants(niveau_instruction_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_exploitants_formation_agricole_id ON exploitants(formation_agricole_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_exploitants_type_assurance_id ON exploitants(type_assurance_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_exploitants_nature_exploitant_id ON exploitants(nature_exploitant_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_exploitations_exploitant_id ON exploitations(exploitant_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_exploitations_commune_id ON exploitations(commune_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_exploitations_statut_juridique_id ON exploitations(statut_juridique_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_exploitations_activite_exploitation_id ON exploitations(activite_exploitation_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_exploitations_type_telephone_id ON exploitations(type_telephone_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_blocks_exploitation_id ON blocks(exploitation_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_blocks_mode_exploi_id ON blocks(mode_exploi_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_blocks_statut_terre_id ON blocks(statut_terre_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_exploitation_accessibilite_accessibilite_id ON exploitation_accessibilite(accessibilite_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_sources_energie_type_source_id ON sources_energie(type_source_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_recensements_campagne_id ON recensements(campagne_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_recensements_exploitation_id ON recensements(exploitation_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_recensements_recenseur_id ON recensements(recenseur_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_recensements_controleur_id ON recensements(controleur_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_recensements_status_id ON recensements(status_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_recensements_date_recensement ON recensements(date_recensement)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_recensements_date_controle ON recensements(date_controle)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_superficies_type_superficie_id ON superficies(type_superficie_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_cultures_type_culture_id ON cultures(type_culture_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_arbres_type_arbre_id ON arbres(type_arbre_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_cheptel_animal_type_id ON cheptel(animal_type_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_bovins_categorie_bovin_id ON bovins(categorie_bovin_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_aviculture_type_aviculture_id ON aviculture(type_aviculture_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_apiculture_type_ruche_id ON apiculture(type_ruche_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_batiments_type_batiment_id ON batiments(type_batiment_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_materiels_type_materiel_id ON materiels(type_materiel_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_main_oeuvre_type_travail_id ON main_oeuvre(type_travail_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_main_oeuvre_sexe_id ON main_oeuvre(sexe_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_main_oeuvre_type_temps_id ON main_oeuvre(type_temps_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_ouvrages_eau_type_ouvrage_id ON ouvrages_eau(type_ouvrage_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_irrigation_mode_irrigation_id ON irrigation(mode_irrigation_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_financements_type_financement_id ON financements(type_financement_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_credit_bancaire_type_credit_id ON credit_bancaire(type_credit_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_soutien_public_type_soutien_id ON soutien_public(type_soutien_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_assurances_agricoles_type_assurance_id ON assurances_agricoles(type_assurance_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_etablissements_proximite_type_etablissement_id ON etablissements_proximite(type_etablissement_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_ecoulements_produits_type_ecoulement_id ON ecoulements_produits(type_ecoulement_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_marches_produits_type_marche_id ON marches_produits(type_marche_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_organisations_agricoles_type_organisation_id ON organisations_agricoles(type_organisation_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_user_sessions_user_active ON user_sessions(user_id, is_active)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_user_sessions_refresh_expiry ON user_sessions(refresh_token_expires_at)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_password_reset_tokens_user_used ON password_reset_tokens(user_id, used_at)")

    # ── SEED DATA: system roles ───────────────────────────────────────────────
    op.execute("""
        INSERT INTO roles(name, description_fr, description_ar)
        SELECT name, description_fr, description_ar FROM (VALUES
            ('admin',      'Administrateur système', 'مدير النظام'),
            ('supervisor', 'Contrôleur',             'مراقب'),
            ('agent',      'Agent recenseur',        'عون الإحصاء')
        ) AS v(name, description_fr, description_ar)
        WHERE NOT EXISTS (SELECT 1 FROM roles LIMIT 1)
    """)

    # ── SEED DATA: wilayas (58 provinces of Algeria) ─────────────────────────
    op.execute("""
        INSERT INTO wilayas(code, nom_fr, nom_ar)
        SELECT code, nom_fr, nom_ar FROM (VALUES
            ('01','Adrar','أدرار'),
            ('02','Chlef','الشلف'),
            ('03','Laghouat','الأغواط'),
            ('04','Oum El Bouaghi','أم البواقي'),
            ('05','Batna','باتنة'),
            ('06','Béjaïa','بجاية'),
            ('07','Biskra','بسكرة'),
            ('08','Béchar','بشار'),
            ('09','Blida','البليدة'),
            ('10','Bouira','البويرة'),
            ('11','Tamanrasset','تمنراست'),
            ('12','Tébessa','تبسة'),
            ('13','Tlemcen','تلمسان'),
            ('14','Tiaret','تيارت'),
            ('15','Tizi Ouzou','تيزي وزو'),
            ('16','Alger','الجزائر'),
            ('17','Djelfa','الجلفة'),
            ('18','Jijel','جيجل'),
            ('19','Sétif','سطيف'),
            ('20','Saïda','سعيدة'),
            ('21','Skikda','سكيكدة'),
            ('22','Sidi Bel Abbès','سيدي بلعباس'),
            ('23','Annaba','عنابة'),
            ('24','Guelma','قالمة'),
            ('25','Constantine','قسنطينة'),
            ('26','Médéa','المدية'),
            ('27','Mostaganem','مستغانم'),
            ('28','M''Sila','المسيلة'),
            ('29','Mascara','معسكر'),
            ('30','Ouargla','ورقلة'),
            ('31','Oran','وهران'),
            ('32','El Bayadh','البيض'),
            ('33','Illizi','إليزي'),
            ('34','Bordj Bou Arréridj','برج بوعريريج'),
            ('35','Boumerdès','بومرداس'),
            ('36','El Tarf','الطارف'),
            ('37','Tindouf','تندوف'),
            ('38','Tissemsilt','تيسمسيلت'),
            ('39','El Oued','الوادي'),
            ('40','Khenchela','خنشلة'),
            ('41','Souk Ahras','سوق أهراس'),
            ('42','Tipaza','تيبازة'),
            ('43','Mila','ميلة'),
            ('44','Aïn Defla','عين الدفلى'),
            ('45','Naâma','النعامة'),
            ('46','Aïn Témouchent','عين تموشنت'),
            ('47','Ghardaïa','غرداية'),
            ('48','Relizane','غليزان'),
            ('49','Timimoun','تيميمون'),
            ('50','Bordj Badji Mokhtar','برج باجي مختار'),
            ('51','Ouled Djellal','أولاد جلال'),
            ('52','Béni Abbès','بني عباس'),
            ('53','In Salah','عين صالح'),
            ('54','In Guezzam','عين قزام'),
            ('55','Touggourt','تقرت'),
            ('56','Djanet','جانت'),
            ('57','El M''Ghair','المغير'),
            ('58','El Menia','المنيعة')
        ) AS v(code, nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM wilayas LIMIT 1)
    """)

    # ── SEED DATA: reference lookup tables ───────────────────────────────────
    op.execute("""
        INSERT INTO niveau_instruction(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Aucun','بدون'),('Primaire','ابتدائي'),('Moyen','متوسط'),
            ('Secondaire','ثانوي'),('Universitaire','جامعي')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM niveau_instruction LIMIT 1)
    """)

    op.execute("""
        INSERT INTO formation_agricole(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Aucun','بدون'),('Perfectionnement','تكوين تكميلي'),
            ('Agent technique','تقني'),('Agent technique spécialisé','تقني متخصص'),
            ('Technicien','تقني سامي'),('Technicien supérieur','تقني سامي متخصص'),
            ('Ingénieur','مهندس'),('Vétérinaire','طبيب بيطري'),
            ('Formation PRCHAT','تكوين PRCHAT')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM formation_agricole LIMIT 1)
    """)

    op.execute("""
        INSERT INTO statut_juridique(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Personne physique','شخص طبيعي'),('Société civile','شركة مدنية'),
            ('SARL','شركة ذات مسؤولية محدودة'),('EURL','مؤسسة ذات مسؤولية محدودة'),
            ('Coopérative','تعاونية'),('Groupement','تجمع'),('Location','إيجار'),
            ('Association','جمعية'),('Partenariat','شراكة'),
            ('Sans statut juridique','بدون صفة قانونية'),('Autre','أخرى')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM statut_juridique LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_accessibilite(id, nom_fr, nom_ar)
        SELECT id, nom_fr, nom_ar FROM (VALUES
            (1,'Route nationale','طريق وطنية'),(2,'Chemin de wilaya','طريق ولائية'),
            (3,'Route communale','طريق بلدية'),(4,'Piste rurale','مسلك ريفي'),
            (5,'Piste agricole','مسلك فلاحي'),(6,'Autre','أخرى')
        ) AS v(id, nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_accessibilite LIMIT 1)
    """)

    op.execute("""
        INSERT INTO mode_exploitation(id, nom_fr, nom_ar)
        SELECT id, nom_fr, nom_ar FROM (VALUES
            (1,'APFA','الاستصلاح في إطار APFA'),
            (2,'EAC','مستثمرة فلاحية جماعية'),
            (3,'EAI','مستثمرة فلاحية فردية'),
            (4,'GCA','مستثمرة فلاحية جماعية'),
            (5,'CDARS','التنمية الريفية CDARS'),
            (6,'Concession CIM 108, CIM 1839','امتياز فلاحي'),
            (7,'Nouvelle concession OTAS','امتياز جديد OTAS'),
            (8,'Nouvelle concession ODAS','امتياز جديد ODAS'),
            (9,'Exploitation sans titre','استغلال بدون سند'),
            (10,'Ferme pilote','مزرعة نموذجية'),
            (11,'Etablissement public (EPA, EPIC, EPE)','مؤسسة عمومية'),
            (12,'Droit d''usage des forêts','حق استعمال الغابات'),
            (13,'Inconnu','غير معروف')
        ) AS v(id, nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM mode_exploitation LIMIT 1)
    """)

    op.execute("""
        INSERT INTO statut_terre(id, nom_fr, nom_ar)
        SELECT id, nom_fr, nom_ar FROM (VALUES
            (1,'Melk personnel titré','ملك شخصي موثق'),
            (2,'Melk personnel non titré','ملك شخصي غير موثق'),
            (3,'Melk en indivision titré','ملك مشترك موثق'),
            (4,'Melk en indivision non titré','ملك مشترك غير موثق'),
            (5,'Domaine public','الملك العمومي'),
            (6,'Domaine privé de l''Etat','ملك خاص للدولة'),
            (7,'Wakf privé','وقف خاص'),
            (8,'Wakf public','وقف عام'),
            (9,'Inconnu','غير معروف')
        ) AS v(id, nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM statut_terre LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_superficie(nom_fr, nom_ar, categorie)
        SELECT nom_fr, nom_ar, categorie FROM (VALUES
            ('Cultures herbacées','محاصيل عشبية','SAU'),
            ('Terres en jachère','أراضي بور','SAU'),
            ('Cultures pérennes','محاصيل دائمة','SAU'),
            ('Prairies naturelles','مروج طبيعية','SAU'),
            ('Pacages et parcours','مراعي','SAT'),
            ('Surfaces improductives','مساحات غير منتجة','SAT'),
            ('Terres forestières','أراضي الغابات','SAT')
        ) AS v(nom_fr, nom_ar, categorie)
        WHERE NOT EXISTS (SELECT 1 FROM type_superficie LIMIT 1)
    """)

    op.execute("""
        INSERT INTO source_energie_type(id, nom_fr, nom_ar)
        SELECT id, nom_fr, nom_ar FROM (VALUES
            (1,'Réseau électrique','الشبكة الكهربائية'),
            (2,'Groupe électrogène','مولد كهربائي'),
            (3,'Énergie solaire','الطاقة الشمسية'),
            (4,'Énergie éolienne','طاقة الرياح'),
            (5,'Autres sources','مصادر أخرى')
        ) AS v(id, nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM source_energie_type LIMIT 1)
    """)

    op.execute("""
        INSERT INTO categorie_culture(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Céréales','الحبوب'),('Légumineuses sèches','البقول الجافة'),
            ('Cultures industrielles','المحاصيل الصناعية'),
            ('Cultures fourragères','المحاصيل العلفية'),
            ('Cultures maraîchères','الخضر'),('Cultures condimentaires','التوابل'),
            ('Plantes aromatiques et médicinales','النباتات العطرية والطبية'),
            ('Autres cultures','محاصيل أخرى')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM categorie_culture LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_arbre(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Olivier','زيتون'),('Figuier','تين'),('Agrumes','حمضيات'),
            ('Pommier','تفاح'),('Amandier','لوز'),('Palmier dattier','نخيل'),
            ('Grenadier','رمان'),('Caroubier','خروب'),('Autres arbres','أشجار أخرى')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_arbre LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_animal(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Bovins','أبقار'),('Ovins','أغنام'),('Caprins','ماعز'),
            ('Camelins','إبل'),('Equins','خيول'),('Mulets','بغال'),
            ('Asins','حمير'),('Cuniculture','أرانب')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_animal LIMIT 1)
    """)

    op.execute("""
        INSERT INTO categorie_bovin(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Vaches laitières BLM','أبقار الحلوب المتطورة'),
            ('Vaches laitières BLA','أبقار الحلوب المحسنة'),
            ('Vaches laitières BLL','أبقار الحلوب الحلية')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM categorie_bovin LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_aviculture(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Poules','دجاج'),('Dindes','ديك رومي'),('Autre aviculture','دواجن أخرى')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_aviculture LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_ruche(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Ruches modernes','خلايا عصرية'),('Ruches traditionnelles','خلايا تقليدية')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_ruche LIMIT 1)
    """)

    op.execute("""
        INSERT INTO categorie_batiment(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Habitation','سكن'),('Élevage','تربية المواشي'),('Production','إنتاج'),
            ('Stockage','تخزين'),('Transformation','تحويل'),('Collecte','جمع')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM categorie_batiment LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_materiel(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Tracteur','جرار'),('Moissonneuse batteuse','حصادة'),
            ('Motoculteur','آلة حرث صغيرة'),('Charrue','محراث'),
            ('Cover crop','آلة تسوية'),('Epandeur d''engrais','آلة نثر السماد'),
            ('Pulvérisateur','آلة رش'),('Semoir','آلة بذر'),
            ('Arracheuse pomme de terre','آلة قلع البطاطا'),('Motopompe','مضخة')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_materiel LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_ouvrage_eau(nom_fr, nom_ar, categorie)
        SELECT nom_fr, nom_ar, categorie FROM (VALUES
            ('Barrage','سد','GPI'),('Station de pompage','محطة ضخ','GPI'),
            ('Forage','بئر ارتوازي','PMH'),('Puits','بئر','PMH'),
            ('Foggara','فقارة','PMH'),('Source','عين ماء','PMH'),
            ('Petit barrage','سد صغير','PMH'),('Retenue collinaire','بحيرة جبلية','PMH')
        ) AS v(nom_fr, nom_ar, categorie)
        WHERE NOT EXISTS (SELECT 1 FROM type_ouvrage_eau LIMIT 1)
    """)

    op.execute("""
        INSERT INTO mode_irrigation(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Aspersion classique','رش'),('Gravitaire','ري سطحي'),
            ('Epandage de crues','ري بالفيض'),('Goutte à goutte','ري بالتنقيط'),
            ('Pivot','محور'),('Enrouleur','مدفع ري'),
            ('Pluie artificielle','أمطار اصطناعية'),('Foggara','فقارة'),('Autre','أخرى')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM mode_irrigation LIMIT 1)
    """)

    op.execute("""
        INSERT INTO mode_stockage_eau(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Bassin de stockage','حوض تخزين'),('Réservoir / citerne','خزان'),
            ('Château d''eau','خزان مرتفع'),('Retenue collinaire','بحيرة جبلية'),
            ('Barrage','سد'),('Autre mode de stockage','طريقة تخزين أخرى')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM mode_stockage_eau LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_travail(nom_fr, nom_ar, categorie)
        SELECT nom_fr, nom_ar, categorie FROM (VALUES
            ('Co-exploitants','مستثمرون مشاركون','familial'),
            ('Ouvriers permanents','عمال دائمون','salarié'),
            ('Ouvriers saisonniers','عمال موسميون','salarié'),
            ('Main d''œuvre familiale','عمل عائلي','familial')
        ) AS v(nom_fr, nom_ar, categorie)
        WHERE NOT EXISTS (SELECT 1 FROM type_travail LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_temps_travail(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Permanent','دائم'),('Saisonnier','موسمي'),('Occasionnel','عرضي')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_temps_travail LIMIT 1)
    """)

    op.execute("""
        INSERT INTO sexe(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Masculin','ذكر'),('Féminin','أنثى')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM sexe LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_assurance(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('CASNOS','كاسنوس'),('CNAS','كنـاس')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_assurance LIMIT 1)
    """)

    op.execute("""
        INSERT INTO nature_exploitant(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Propriétaire','مالك'),('Locataire','مستأجر'),('Autre','أخرى')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM nature_exploitant LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_activite(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Production végétale','إنتاج نباتي'),
            ('Production animale','إنتاج حيواني'),
            ('Mixte','نشاط مختلط')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_activite LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_telephone(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Fixe','هاتف ثابت'),('Mobile','هاتف نقال')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_telephone LIMIT 1)
    """)

    op.execute("""
        INSERT INTO recensement_status(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('En cours','قيد الإنجاز'),('Recensé','تم الإحصاء'),
            ('Contrôlé','تم المراقبة'),('Validé','تم الاعتماد'),('Rejeté','مرفوض')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM recensement_status LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_financement(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Ressources propres','موارد ذاتية'),('Crédit bancaire','قرض بنكي'),
            ('Soutien public','دعم عمومي'),('Emprunt à un tiers','قرض من الغير')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_financement LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_credit_bancaire(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Ettahadi','الاتحادي'),('Classique','كلاسيكي'),
            ('Leasing','إيجار تمويلي'),('Rfig','رفيق')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_credit_bancaire LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_soutien_public(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Financier','مالي'),('Matériel','عتاد'),('Cultures','محاصيل')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_soutien_public LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_assurance_agricole(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Terre','الأرض'),('Personnel','العمال'),('Cultures','المحاصيل'),
            ('Bâtiments','المباني'),('Matériels','العتاد'),('Cheptel','المواشي')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_assurance_agricole LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_etablissement_proximite(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Banque','بنك'),('Poste','البريد'),('Assurances','التأمينات'),
            ('Fournisseur','مورد'),('Vétérinaire','طبيب بيطري'),
            ('Laboratoire','مخبر'),('BET','مكتب دراسات'),
            ('Coopératives spécialisées','تعاونيات متخصصة')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_etablissement_proximite LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_ecoulement(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Vente sur pied','بيع على الحقل'),('Au marché de gros','سوق الجملة'),
            ('Intermédiaire','وسيط'),('Vente directe','بيع مباشر')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_ecoulement LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_marche(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Local','محلي'),('National','وطني'),('International','دولي')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_marche LIMIT 1)
    """)

    op.execute("""
        INSERT INTO type_organisation_agricole(nom_fr, nom_ar)
        SELECT nom_fr, nom_ar FROM (VALUES
            ('Coopérative agricole','تعاونية فلاحية'),
            ('Association professionnelle agricole','جمعية مهنية فلاحية'),
            ('Groupe intérêt commun (GIC)','مجموعة المصالح المشتركة'),
            ('Conseil de wilaya interprofessionnel des filières agricoles (CWIFA)','المجلس الولائي المهني'),
            ('Autres associations','جمعيات أخرى')
        ) AS v(nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_organisation_agricole LIMIT 1)
    """)

    # type_culture and type_batiment depend on their parent category tables
    # Inserted after categories are seeded
    op.execute("""
        INSERT INTO type_batiment(nom_fr, nom_ar, categorie_id)
        SELECT nom_fr, nom_ar, categorie_id FROM (VALUES
            ('Bâtiment d''habitation','سكن',1),
            ('Bergerie','إسطبل الأغنام',2),
            ('Étable','إسطبل الأبقار',2),
            ('Poulailler','بيت الدواجن',2),
            ('Serre tunnel','بيت بلاستيكي نفق',3),
            ('Serre multi chapelle','بيت بلاستيكي متعدد',3),
            ('Bâtiment de stockage','مخزن',4),
            ('Chambre froide','غرفة تبريد',4),
            ('Unité de transformation','وحدة تحويل',5),
            ('Centre de collecte de lait','مركز جمع الحليب',6)
        ) AS v(nom_fr, nom_ar, categorie_id)
        WHERE NOT EXISTS (SELECT 1 FROM type_batiment LIMIT 1)
    """)

    # type_culture seed – full list aligned with 4-REFERENCES.sql
    op.execute("""
        INSERT INTO type_culture(categorie_id, nom_fr, nom_ar)
        SELECT categorie_id, nom_fr, nom_ar FROM (VALUES
            -- Céréales (1)
            (1,'Blé dur','قمح صلب'),(1,'Blé tendre','قمح لين'),(1,'Orge','شعير'),
            (1,'Avoine','شوفان'),(1,'Maïs grain','ذرة'),(1,'Maïs fourrager','ذرة علفية'),
            (1,'Sorgho','ذرة رفيعة'),(1,'Mil','دخن'),(1,'Triticale','تريتيكال'),
            -- Légumineuses sèches (2)
            (2,'Pois chiche','حمص'),(2,'Lentilles','عدس'),(2,'Fève','فول'),
            (2,'Féverole','فول علفي'),(2,'Haricot sec','فاصوليا جافة'),
            (2,'Pois sec','بازلاء جافة'),(2,'Lupin','ترمس'),
            -- Cultures industrielles (3)
            (3,'Tournesol','عباد الشمس'),(3,'Colza','سلجم زيتي'),(3,'Soja','صوجا'),
            (3,'Betterave sucrière','شمندر سكري'),(3,'Tabac','تبغ'),
            (3,'Coton','قطن'),(3,'Tomate industrielle','طماطم صناعية'),
            -- Cultures fourragères (4)
            (4,'Luzerne','فصة'),(4,'Sulla','سولا'),(4,'Trèfle','برسيم'),
            (4,'Ray grass','راي غراس'),(4,'Orge fourragère','شعير علفي'),
            (4,'Avoine fourragère','شوفان علفي'),(4,'Maïs ensilage','ذرة سيلاج'),
            -- Cultures maraîchères (5)
            (5,'Pomme de terre','بطاطا'),(5,'Oignon','بصل'),(5,'Ail','ثوم'),
            (5,'Tomate','طماطم'),(5,'Poivron','فلفل'),(5,'Piment','فلفل حار'),
            (5,'Aubergine','باذنجان'),(5,'Courgette','كوسة'),(5,'Concombre','خيار'),
            (5,'Carotte','جزر'),(5,'Navet','لفت'),(5,'Betterave','شمندر'),
            (5,'Chou','كرنب'),(5,'Chou fleur','قرنبيط'),(5,'Laitue','خس'),
            (5,'Haricot vert','فاصوليا خضراء'),(5,'Pastèque','بطيخ'),(5,'Melon','شمام'),
            -- Cultures condimentaires (6)
            (6,'Coriandre','قزبر'),(6,'Persil','معدنوس'),(6,'Cumin','كمون'),
            (6,'Fenouil','شمر'),(6,'Anis','يانسون'),
            -- Plantes aromatiques et médicinales (7)
            (7,'Romarin','إكليل الجبل'),(7,'Thym','زعتر'),(7,'Lavande','خزامى'),
            (7,'Menthe','نعناع'),(7,'Verveine','لويزة'),
            -- Autres cultures (8)
            (8,'Autres cultures','محاصيل أخرى')
        ) AS v(categorie_id, nom_fr, nom_ar)
        WHERE NOT EXISTS (SELECT 1 FROM type_culture LIMIT 1)
    """)

    # ── SEED DATA: communes (loaded from GeoJSON at migration time) ───────────
    _communes_sql = _build_communes_insert_sql()
    if _communes_sql:
        op.execute(_communes_sql)
    else:
        op.execute("""
            DO $$
            BEGIN
                RAISE NOTICE
                    'communes.json not found – communes table is empty. '
                    'Seed manually with seed_data.py or import the GeoJSON.';
            END
            $$
        """)


def downgrade() -> None:
    # Drop all tables in reverse FK dependency order
    tables = [
        "organisations_agricoles", "marches_produits", "ecoulements_produits",
        "etablissements_proximite", "assurances_agricoles", "soutien_public",
        "credit_bancaire", "financements",
        "intrants", "irrigation", "ouvrages_eau",
        "menage_agricole", "main_oeuvre", "materiels", "batiments",
        "apiculture", "aviculture", "bovins", "cheptel",
        "arbres", "cultures", "superficies",
        "recensements", "recensement_campagne",
        "blocks", "sources_energie", "exploitation_accessibilite", "exploitations",
        "exploitants",
        "communes", "wilayas",
        "user_roles", "password_reset_tokens", "user_sessions", "users", "roles",
        "type_culture", "categorie_culture",
        "type_batiment", "categorie_batiment",
        "type_materiel", "type_ouvrage_eau", "mode_irrigation", "mode_stockage_eau",
        "type_travail", "type_temps_travail", "sexe",
        "type_accessibilite", "mode_exploitation", "statut_terre", "type_superficie",
        "source_energie_type", "type_arbre", "type_animal", "categorie_bovin",
        "type_aviculture", "type_ruche",
        "type_assurance", "nature_exploitant", "type_activite", "type_telephone",
        "recensement_status", "statut_juridique", "formation_agricole",
        "niveau_instruction",
        "type_financement", "type_credit_bancaire", "type_soutien_public",
        "type_assurance_agricole", "type_etablissement_proximite",
        "type_ecoulement", "type_marche", "type_organisation_agricole",
    ]
    for table in tables:
        op.execute(f"DROP TABLE IF EXISTS {table} CASCADE")
