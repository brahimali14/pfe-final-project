"""
dashboard_models.py — Group 9 (AgriDash)
Read-only SQLAlchemy models using DashBase (separate declarative base).

"""

from sqlalchemy import (
    Column,
    Integer,
    BigInteger,
    String,
    Boolean,
    Numeric,
    Date,
    DateTime,
    Text,
    SmallInteger,
)
from sqlalchemy.orm import declarative_base

# ── Separate declarative base for Group 9 ─────────────────────────────────────
# Do NOT use Base from any other group's module.
DashBase = declarative_base()


# ══════════════════════════════════════════════════════════════════════════════
# REFERENCE / LOOKUP TABLES
# ══════════════════════════════════════════════════════════════════════════════

class Wilaya(DashBase):
    """wilayas(id, code, nom_fr, nom_ar)"""
    __tablename__ = "wilayas"
    __table_args__ = {"extend_existing": True}

    id     = Column(Integer, primary_key=True)
    code   = Column(String(5))
    nom_fr = Column(String(100))
    nom_ar = Column(String(100))


class Commune(DashBase):
    """communes(id, wilaya_id, nom_fr, nom_ar)"""
    __tablename__ = "communes"
    __table_args__ = {"extend_existing": True}

    id        = Column(Integer, primary_key=True)
    wilaya_id = Column(Integer)
    nom_fr    = Column(String(100))
    nom_ar    = Column(String(100))


class RecensementCampagne(DashBase):
    """recensement_campagne(id, nom_fr, nom_ar, annee, date_debut, date_fin)"""
    __tablename__ = "recensement_campagne"
    __table_args__ = {"extend_existing": True}

    id         = Column(Integer, primary_key=True)
    nom_fr     = Column(String(200))
    nom_ar     = Column(String(200))
    annee      = Column(Integer)
    date_debut = Column(Date)
    date_fin   = Column(Date)


class RecensementStatus(DashBase):
    """
    recensement_status(id, nom_fr, nom_ar)
    Values: 1:En cours, 2:Recensé, 3:Contrôlé, 4:Validé, 5:Rejeté
    """
    __tablename__ = "recensement_status"
    __table_args__ = {"extend_existing": True}

    id     = Column(Integer, primary_key=True)
    nom_fr = Column(String(100))
    nom_ar = Column(String(100))


# ══════════════════════════════════════════════════════════════════════════════
# CORE TABLES
# ══════════════════════════════════════════════════════════════════════════════

class Exploitant(DashBase):
    """
    exploitants(id, sexe_id, date_naissance, niveau_instruction_id,
                formation_agricole_id, inscrit_chambre_agri,
                issu_famille_agricole, nature_exploitant_id)
    """
    __tablename__ = "exploitants"
    __table_args__ = {"extend_existing": True}

    id                      = Column(Integer, primary_key=True)
    sexe_id                 = Column(Integer)   # e.g. 1=Masculin, 2=Féminin
    date_naissance          = Column(Date)
    niveau_instruction_id   = Column(Integer)
    formation_agricole_id   = Column(Integer)
    inscrit_chambre_agri    = Column(Boolean)
    issu_famille_agricole   = Column(Boolean)
    nature_exploitant_id    = Column(Integer)


class Exploitation(DashBase):
    """
    exploitations(id, exploitant_id, commune_id, activite_exploitation_id,
                  acces_reseau_electrique, acces_internet, statut_juridique_id)
    """
    __tablename__ = "exploitations"
    __table_args__ = {"extend_existing": True}

    id                       = Column(Integer, primary_key=True)
    exploitant_id            = Column(Integer)
    commune_id               = Column(Integer)
    activite_exploitation_id = Column(Integer)
    acces_reseau_electrique  = Column(Boolean)
    acces_internet           = Column(Boolean)
    statut_juridique_id      = Column(Integer)


class Recensement(DashBase):
    """
    recensements(id, campagne_id, exploitation_id, recenseur_id, status_id,
                 date_recensement, date_controle)
    """
    __tablename__ = "recensements"
    __table_args__ = {"extend_existing": True}

    id                = Column(Integer, primary_key=True)
    campagne_id       = Column(Integer)
    exploitation_id   = Column(Integer)
    recenseur_id      = Column(Integer)
    status_id         = Column(Integer)
    date_recensement  = Column(Date)
    date_controle     = Column(Date)


# ══════════════════════════════════════════════════════════════════════════════
# AGRICULTURE TABLES
# ══════════════════════════════════════════════════════════════════════════════

class Superficie(DashBase):
    """superficies(recensement_id, type_superficie_id, surface_sec, surface_irrigue)"""
    __tablename__ = "superficies"
    __table_args__ = {"extend_existing": True}

    recensement_id    = Column(Integer, primary_key=True)
    type_superficie_id = Column(Integer, primary_key=True)
    surface_sec       = Column(Numeric(12, 2))
    surface_irrigue   = Column(Numeric(12, 2))


class Culture(DashBase):
    """
    cultures(recensement_id, type_culture_id, surface_sec,
             surface_irrigue, surface_intercalaire)
    """
    __tablename__ = "cultures"
    __table_args__ = {"extend_existing": True}

    recensement_id     = Column(Integer, primary_key=True)
    type_culture_id    = Column(Integer, primary_key=True)
    surface_sec        = Column(Numeric(12, 2))
    surface_irrigue    = Column(Numeric(12, 2))
    surface_intercalaire = Column(Numeric(12, 2))


class Arbre(DashBase):
    """arbres(recensement_id, type_arbre_id, nombre)"""
    __tablename__ = "arbres"
    __table_args__ = {"extend_existing": True}

    recensement_id = Column(Integer, primary_key=True)
    type_arbre_id  = Column(Integer, primary_key=True)
    nombre         = Column(Integer)


class Cheptel(DashBase):
    """cheptel(recensement_id, animal_type_id, nombre_total, nb_femelle)"""
    __tablename__ = "cheptel"
    __table_args__ = {"extend_existing": True}

    recensement_id = Column(Integer, primary_key=True)
    animal_type_id = Column(Integer, primary_key=True)
    nombre_total   = Column(Integer)
    nb_femelle     = Column(Integer)


class Bovin(DashBase):
    """bovins(recensement_id, categorie_bovin_id, nombre)"""
    __tablename__ = "bovins"
    __table_args__ = {"extend_existing": True}

    recensement_id    = Column(Integer, primary_key=True)
    categorie_bovin_id = Column(Integer, primary_key=True)
    nombre            = Column(Integer)


class Aviculture(DashBase):
    """aviculture(recensement_id, type_aviculture_id, nb_ponte, nb_chaire)"""
    __tablename__ = "aviculture"
    __table_args__ = {"extend_existing": True}

    recensement_id    = Column(Integer, primary_key=True)
    type_aviculture_id = Column(Integer, primary_key=True)
    nb_ponte          = Column(Integer)
    nb_chaire         = Column(Integer)


class Apiculture(DashBase):
    """apiculture(recensement_id, type_ruche_id, nb_ruches_total, nb_ruches_pleine)"""
    __tablename__ = "apiculture"
    __table_args__ = {"extend_existing": True}

    recensement_id    = Column(Integer, primary_key=True)
    type_ruche_id     = Column(Integer, primary_key=True)
    nb_ruches_total   = Column(Integer)
    nb_ruches_pleine  = Column(Integer)


class Irrigation(DashBase):
    """irrigation(recensement_id, mode_irrigation_id, surface)"""
    __tablename__ = "irrigation"
    __table_args__ = {"extend_existing": True}

    recensement_id    = Column(Integer, primary_key=True)
    mode_irrigation_id = Column(Integer, primary_key=True)
    surface           = Column(Numeric(12, 2))


class OuvrageEau(DashBase):
    """ouvrages_eau(recensement_id, type_ouvrage_id, nombre)"""
    __tablename__ = "ouvrages_eau"
    __table_args__ = {"extend_existing": True}

    recensement_id = Column(Integer, primary_key=True)
    type_ouvrage_id = Column(Integer, primary_key=True)
    nombre         = Column(Integer)


class Intrant(DashBase):
    """
    intrants(recensement_id, semences_certifiees, engrais_azotes,
             engrais_phosphates, engrais_potassiques, pesticides,
             herbicides, fongicides)
    Note: column list may vary; extend as needed for your actual DB schema.
    """
    __tablename__ = "intrants"
    __table_args__ = {"extend_existing": True}

    recensement_id       = Column(Integer, primary_key=True)
    semences_certifiees  = Column(Boolean)
    engrais_azotes       = Column(Boolean)
    engrais_phosphates   = Column(Boolean)
    engrais_potassiques  = Column(Boolean)
    pesticides           = Column(Boolean)
    herbicides           = Column(Boolean)
    fongicides           = Column(Boolean)


class Materiel(DashBase):
    """materiels(recensement_id, type_materiel_id, nombre)"""
    __tablename__ = "materiels"
    __table_args__ = {"extend_existing": True}

    recensement_id   = Column(Integer, primary_key=True)
    type_materiel_id = Column(Integer, primary_key=True)
    nombre           = Column(Integer)


class Batiment(DashBase):
    """batiments(recensement_id, type_batiment_id, nombre, surface)"""
    __tablename__ = "batiments"
    __table_args__ = {"extend_existing": True}

    recensement_id   = Column(Integer, primary_key=True)
    type_batiment_id = Column(Integer, primary_key=True)
    nombre           = Column(Integer)
    surface          = Column(Numeric(12, 2))


class Block(DashBase):
    """blocks(id, exploitation_id, mode_exploi_id, statut_terre_id, superficie)"""
    __tablename__ = "blocks"
    __table_args__ = {"extend_existing": True}

    id              = Column(Integer, primary_key=True)
    exploitation_id = Column(Integer)
    mode_exploi_id  = Column(Integer)
    statut_terre_id = Column(Integer)
    superficie      = Column(Numeric(12, 2))


class SourceEnergie(DashBase):
    """sources_energie(exploitation_id, type_source_id)"""
    __tablename__ = "sources_energie"
    __table_args__ = {"extend_existing": True}

    exploitation_id = Column(Integer, primary_key=True)
    type_source_id  = Column(Integer, primary_key=True)
