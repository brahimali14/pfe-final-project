import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.recensements.financement import Financement, CreditBancaire, SoutienPublic
from app.schemas.recensements.financement_schema import FinancementCreate, FinancementUpdate, CreditBancaireCreate, CreditBancaireUpdate, SoutienPublicCreate, SoutienPublicUpdate

logger = logging.getLogger(__name__)

class FinancementService:
    @staticmethod
    def get_financements(db: Session, recensement_id: int | None = None) -> List[Financement]:
        logger.debug(f"DB query: get_financements recensement_id={recensement_id}")
        query = db.query(Financement)
        if recensement_id is not None:
            query = query.filter(Financement.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_financement_by_id(db: Session, recensement_id: int, type_financement_id: int) -> Financement:
        logger.debug(f"DB query: get_financement_by_id id={recensement_id}")
        return db.query(Financement).filter(Financement.recensement_id == recensement_id, Financement.type_financement_id == type_financement_id).first()

    @staticmethod
    def create_financement(db: Session, financement: FinancementCreate) -> Financement:
        logger.info("Creating financement")
        db_financement = Financement(**financement.model_dump())
        db.add(db_financement)
        db.commit()
        db.refresh(db_financement)
        return db_financement

    @staticmethod
    def update_financement(db: Session, recensement_id: int, type_financement_id: int, financement_update: FinancementUpdate) -> Financement:
        logger.info(f"Updating financement id={recensement_id}")
        db_financement = db.query(Financement).filter(Financement.recensement_id == recensement_id, Financement.type_financement_id == type_financement_id).first()
        if db_financement:
            for key, value in financement_update.model_dump(exclude_unset=True).items():
                setattr(db_financement, key, value)
            db.commit()
            db.refresh(db_financement)
        return db_financement

    @staticmethod
    def delete_financement(db: Session, recensement_id: int, type_financement_id: int):
        logger.info(f"Deleting financement id={recensement_id}")
        db_financement = db.query(Financement).filter(Financement.recensement_id == recensement_id, Financement.type_financement_id == type_financement_id).first()
        if db_financement:
            db.delete(db_financement)
            db.commit()

    @staticmethod
    def get_credit_bancaires(db: Session, recensement_id: int | None = None) -> List[CreditBancaire]:
        logger.debug(f"DB query: get_credit_bancaires recensement_id={recensement_id}")
        query = db.query(CreditBancaire)
        if recensement_id is not None:
            query = query.filter(CreditBancaire.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_credit_bancaire_by_id(db: Session, recensement_id: int, type_credit_id: int) -> CreditBancaire:
        logger.debug(f"DB query: get_credit_bancaire_by_id id={recensement_id}")
        return db.query(CreditBancaire).filter(CreditBancaire.recensement_id == recensement_id, CreditBancaire.type_credit_id == type_credit_id).first()

    @staticmethod
    def create_credit_bancaire(db: Session, credit_bancaire: CreditBancaireCreate) -> CreditBancaire:
        logger.info("Creating credit_bancaire")
        db_credit_bancaire = CreditBancaire(**credit_bancaire.model_dump())
        db.add(db_credit_bancaire)
        db.commit()
        db.refresh(db_credit_bancaire)
        return db_credit_bancaire

    @staticmethod
    def update_credit_bancaire(db: Session, recensement_id: int, type_credit_id: int, credit_bancaire_update: CreditBancaireUpdate) -> CreditBancaire:
        logger.info(f"Updating credit_bancaire id={recensement_id}")
        db_credit_bancaire = db.query(CreditBancaire).filter(CreditBancaire.recensement_id == recensement_id, CreditBancaire.type_credit_id == type_credit_id).first()
        if db_credit_bancaire:
            for key, value in credit_bancaire_update.model_dump(exclude_unset=True).items():
                setattr(db_credit_bancaire, key, value)
            db.commit()
            db.refresh(db_credit_bancaire)
        return db_credit_bancaire

    @staticmethod
    def delete_credit_bancaire(db: Session, recensement_id: int, type_credit_id: int):
        logger.info(f"Deleting credit_bancaire id={recensement_id}")
        db_credit_bancaire = db.query(CreditBancaire).filter(CreditBancaire.recensement_id == recensement_id, CreditBancaire.type_credit_id == type_credit_id).first()
        if db_credit_bancaire:
            db.delete(db_credit_bancaire)
            db.commit()

    @staticmethod
    def get_soutien_publics(db: Session, recensement_id: int | None = None) -> List[SoutienPublic]:
        logger.debug(f"DB query: get_soutien_publics recensement_id={recensement_id}")
        query = db.query(SoutienPublic)
        if recensement_id is not None:
            query = query.filter(SoutienPublic.recensement_id == recensement_id)
        return query.all()

    @staticmethod
    def get_soutien_public_by_id(db: Session, recensement_id: int, type_soutien_id: int) -> SoutienPublic:
        logger.debug(f"DB query: get_soutien_public_by_id id={recensement_id}")
        return db.query(SoutienPublic).filter(SoutienPublic.recensement_id == recensement_id, SoutienPublic.type_soutien_id == type_soutien_id).first()

    @staticmethod
    def create_soutien_public(db: Session, soutien_public: SoutienPublicCreate) -> SoutienPublic:
        logger.info("Creating soutien_public")
        db_soutien_public = SoutienPublic(**soutien_public.model_dump())
        db.add(db_soutien_public)
        db.commit()
        db.refresh(db_soutien_public)
        return db_soutien_public

    @staticmethod
    def update_soutien_public(db: Session, recensement_id: int, type_soutien_id: int, soutien_public_update: SoutienPublicUpdate) -> SoutienPublic:
        logger.info(f"Updating soutien_public id={recensement_id}")
        db_soutien_public = db.query(SoutienPublic).filter(SoutienPublic.recensement_id == recensement_id, SoutienPublic.type_soutien_id == type_soutien_id).first()
        if db_soutien_public:
            for key, value in soutien_public_update.model_dump(exclude_unset=True).items():
                setattr(db_soutien_public, key, value)
            db.commit()
            db.refresh(db_soutien_public)
        return db_soutien_public

    @staticmethod
    def delete_soutien_public(db: Session, recensement_id: int, type_soutien_id: int):
        logger.info(f"Deleting soutien_public id={recensement_id}")
        db_soutien_public = db.query(SoutienPublic).filter(SoutienPublic.recensement_id == recensement_id, SoutienPublic.type_soutien_id == type_soutien_id).first()
        if db_soutien_public:
            db.delete(db_soutien_public)
            db.commit()