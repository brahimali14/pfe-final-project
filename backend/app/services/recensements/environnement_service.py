import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.recensements.environnement import EtablissementProximite, EcoulementProduit, MarcheProduit, OrganisationAgricole
from app.schemas.recensements.environnement_schema import EtablissementProximiteCreate, EtablissementProximiteUpdate, EcoulementProduitCreate, EcoulementProduitUpdate, MarcheProduitCreate, MarcheProduitUpdate, OrganisationAgricoleCreate, OrganisationAgricoleUpdate

logger = logging.getLogger(__name__)

class EnvironnementService:
    @staticmethod
    def get_etablissements_proximite(db: Session, recensement_id: int | None = None) -> List[EtablissementProximite]:
        logger.debug(f"DB query: get_etablissements_proximite recensement_id={recensement_id}")
        query = db.query(EtablissementProximite)
        if recensement_id is not None:
            query = query.filter(EtablissementProximite.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_etablissement_proximite_by_id(db: Session, recensement_id: int, type_etablissement_id: int) -> EtablissementProximite:
        logger.debug(f"DB query: get_etablissement_proximite_by_id id={recensement_id}")
        return db.query(EtablissementProximite).filter(EtablissementProximite.recensement_id == recensement_id, EtablissementProximite.type_etablissement_id == type_etablissement_id).first()

    @staticmethod
    def create_etablissement_proximite(db: Session, etablissement_proximite: EtablissementProximiteCreate) -> EtablissementProximite:
        logger.info("Creating etablissement_proximite")
        db_etablissement_proximite = EtablissementProximite(**etablissement_proximite.model_dump())
        db.add(db_etablissement_proximite)
        db.commit()
        db.refresh(db_etablissement_proximite)
        return db_etablissement_proximite

    @staticmethod
    def update_etablissement_proximite(db: Session, recensement_id: int, type_etablissement_id: int, etablissement_proximite_update: EtablissementProximiteUpdate) -> EtablissementProximite:
        logger.info(f"Updating etablissement_proximite id={recensement_id}")
        db_etablissement_proximite = db.query(EtablissementProximite).filter(EtablissementProximite.recensement_id == recensement_id, EtablissementProximite.type_etablissement_id == type_etablissement_id).first()
        if db_etablissement_proximite:
            for key, value in etablissement_proximite_update.model_dump(exclude_unset=True).items():
                setattr(db_etablissement_proximite, key, value)
            db.commit()
            db.refresh(db_etablissement_proximite)
        return db_etablissement_proximite

    @staticmethod
    def delete_etablissement_proximite(db: Session, recensement_id: int, type_etablissement_id: int):
        logger.info(f"Deleting etablissement_proximite id={recensement_id}")
        db_etablissement_proximite = db.query(EtablissementProximite).filter(EtablissementProximite.recensement_id == recensement_id, EtablissementProximite.type_etablissement_id == type_etablissement_id).first()
        if db_etablissement_proximite:
            db.delete(db_etablissement_proximite)
            db.commit()

    @staticmethod
    def get_ecoulements_produits(db: Session, recensement_id: int | None = None) -> List[EcoulementProduit]:
        logger.debug(f"DB query: get_ecoulements_produits recensement_id={recensement_id}")
        query = db.query(EcoulementProduit)
        if recensement_id is not None:
            query = query.filter(EcoulementProduit.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_ecoulement_produit_by_id(db: Session, recensement_id: int, type_ecoulement_id: int) -> EcoulementProduit:
        logger.debug(f"DB query: get_ecoulement_produit_by_id id={recensement_id}")
        return db.query(EcoulementProduit).filter(EcoulementProduit.recensement_id == recensement_id, EcoulementProduit.type_ecoulement_id == type_ecoulement_id).first()

    @staticmethod
    def create_ecoulement_produit(db: Session, ecoulement_produit: EcoulementProduitCreate) -> EcoulementProduit:
        logger.info("Creating ecoulement_produit")
        db_ecoulement_produit = EcoulementProduit(**ecoulement_produit.model_dump())
        db.add(db_ecoulement_produit)
        db.commit()
        db.refresh(db_ecoulement_produit)
        return db_ecoulement_produit

    @staticmethod
    def update_ecoulement_produit(db: Session, recensement_id: int, type_ecoulement_id: int, ecoulement_produit_update: EcoulementProduitUpdate) -> EcoulementProduit:
        logger.info(f"Updating ecoulement_produit id={recensement_id}")
        db_ecoulement_produit = db.query(EcoulementProduit).filter(EcoulementProduit.recensement_id == recensement_id, EcoulementProduit.type_ecoulement_id == type_ecoulement_id).first()
        if db_ecoulement_produit:
            for key, value in ecoulement_produit_update.model_dump(exclude_unset=True).items():
                setattr(db_ecoulement_produit, key, value)
            db.commit()
            db.refresh(db_ecoulement_produit)
        return db_ecoulement_produit

    @staticmethod
    def delete_ecoulement_produit(db: Session, recensement_id: int, type_ecoulement_id: int):
        logger.info(f"Deleting ecoulement_produit id={recensement_id}")
        db_ecoulement_produit = db.query(EcoulementProduit).filter(EcoulementProduit.recensement_id == recensement_id, EcoulementProduit.type_ecoulement_id == type_ecoulement_id).first()
        if db_ecoulement_produit:
            db.delete(db_ecoulement_produit)
            db.commit()

    @staticmethod
    def get_marches_produits(db: Session, recensement_id: int | None = None) -> List[MarcheProduit]:
        logger.debug(f"DB query: get_marches_produits recensement_id={recensement_id}")
        query = db.query(MarcheProduit)
        if recensement_id is not None:
            query = query.filter(MarcheProduit.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_marche_produit_by_id(db: Session, recensement_id: int, type_marche_id: int) -> MarcheProduit:
        logger.debug(f"DB query: get_marche_produit_by_id id={recensement_id}")
        return db.query(MarcheProduit).filter(MarcheProduit.recensement_id == recensement_id, MarcheProduit.type_marche_id == type_marche_id).first()

    @staticmethod
    def create_marche_produit(db: Session, marche_produit: MarcheProduitCreate) -> MarcheProduit:
        logger.info("Creating marche_produit")
        db_marche_produit = MarcheProduit(**marche_produit.model_dump())
        db.add(db_marche_produit)
        db.commit()
        db.refresh(db_marche_produit)
        return db_marche_produit

    @staticmethod
    def update_marche_produit(db: Session, recensement_id: int, type_marche_id: int, marche_produit_update: MarcheProduitUpdate) -> MarcheProduit:
        logger.info(f"Updating marche_produit id={recensement_id}")
        db_marche_produit = db.query(MarcheProduit).filter(MarcheProduit.recensement_id == recensement_id, MarcheProduit.type_marche_id == type_marche_id).first()
        if db_marche_produit:
            for key, value in marche_produit_update.model_dump(exclude_unset=True).items():
                setattr(db_marche_produit, key, value)
            db.commit()
            db.refresh(db_marche_produit)
        return db_marche_produit

    @staticmethod
    def delete_marche_produit(db: Session, recensement_id: int, type_marche_id: int):
        logger.info(f"Deleting marche_produit id={recensement_id}")
        db_marche_produit = db.query(MarcheProduit).filter(MarcheProduit.recensement_id == recensement_id, MarcheProduit.type_marche_id == type_marche_id).first()
        if db_marche_produit:
            db.delete(db_marche_produit)
            db.commit()

    @staticmethod
    def get_organisations_agricoles(db: Session, recensement_id: int | None = None) -> List[OrganisationAgricole]:
        logger.debug(f"DB query: get_organisations_agricoles recensement_id={recensement_id}")
        query = db.query(OrganisationAgricole)
        if recensement_id is not None:
            query = query.filter(OrganisationAgricole.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_organisation_agricole_by_id(db: Session, recensement_id: int, type_organisation_id: int) -> OrganisationAgricole:
        logger.debug(f"DB query: get_organisation_agricole_by_id id={recensement_id}")
        return db.query(OrganisationAgricole).filter(OrganisationAgricole.recensement_id == recensement_id, OrganisationAgricole.type_organisation_id == type_organisation_id).first()

    @staticmethod
    def create_organisation_agricole(db: Session, organisation_agricole: OrganisationAgricoleCreate) -> OrganisationAgricole:
        logger.info("Creating organisation_agricole")
        db_organisation_agricole = OrganisationAgricole(**organisation_agricole.model_dump())
        db.add(db_organisation_agricole)
        db.commit()
        db.refresh(db_organisation_agricole)
        return db_organisation_agricole

    @staticmethod
    def update_organisation_agricole(db: Session, recensement_id: int, type_organisation_id: int, organisation_agricole_update: OrganisationAgricoleUpdate) -> OrganisationAgricole:
        logger.info(f"Updating organisation_agricole id={recensement_id}")
        db_organisation_agricole = db.query(OrganisationAgricole).filter(OrganisationAgricole.recensement_id == recensement_id, OrganisationAgricole.type_organisation_id == type_organisation_id).first()
        if db_organisation_agricole:
            for key, value in organisation_agricole_update.model_dump(exclude_unset=True).items():
                setattr(db_organisation_agricole, key, value)
            db.commit()
            db.refresh(db_organisation_agricole)
        return db_organisation_agricole

    @staticmethod
    def delete_organisation_agricole(db: Session, recensement_id: int, type_organisation_id: int):
        logger.info(f"Deleting organisation_agricole id={recensement_id}")
        db_organisation_agricole = db.query(OrganisationAgricole).filter(OrganisationAgricole.recensement_id == recensement_id, OrganisationAgricole.type_organisation_id == type_organisation_id).first()
        if db_organisation_agricole:
            db.delete(db_organisation_agricole)
            db.commit()