import logging
from sqlalchemy.orm import Session
from typing import List
from app.models.references.type_credit_bancaire import TypeCreditBancaire
from app.schemas.references.type_credit_bancaire_schema import TypeCreditBancaireCreate, TypeCreditBancaireUpdate

logger = logging.getLogger(__name__)

class TypeCreditBancaireService:
    @staticmethod
    def get_type_credit_bancaires(db: Session) -> List[TypeCreditBancaire]:
        logger.debug(f"DB query: get_type_credit_bancaires")
        return db.query(TypeCreditBancaire).all()

    @staticmethod
    def get_type_credit_bancaire_by_id(db: Session, type_credit_bancaire_id: int) -> TypeCreditBancaire:
        logger.debug(f"DB query: get_type_credit_bancaire_by_id id={type_credit_bancaire_id}")
        return db.query(TypeCreditBancaire).filter(TypeCreditBancaire.id == type_credit_bancaire_id).first()

    @staticmethod
    def create_type_credit_bancaire(db: Session, type_credit_bancaire: TypeCreditBancaireCreate) -> TypeCreditBancaire:
        logger.info("Creating type_credit_bancaire")
        db_type_credit_bancaire = TypeCreditBancaire(**type_credit_bancaire.model_dump())
        db.add(db_type_credit_bancaire)
        db.commit()
        db.refresh(db_type_credit_bancaire)
        return db_type_credit_bancaire

    @staticmethod
    def update_type_credit_bancaire(db: Session, type_credit_bancaire_id: int, type_credit_bancaire_update: TypeCreditBancaireUpdate) -> TypeCreditBancaire:
        logger.info(f"Updating type_credit_bancaire id={type_credit_bancaire_id}")
        db_type_credit_bancaire = db.query(TypeCreditBancaire).filter(TypeCreditBancaire.id == type_credit_bancaire_id).first()
        if db_type_credit_bancaire:
            for key, value in type_credit_bancaire_update.model_dump(exclude_unset=True).items():
                setattr(db_type_credit_bancaire, key, value)
            db.commit()
            db.refresh(db_type_credit_bancaire)
        return db_type_credit_bancaire

    @staticmethod
    def delete_type_credit_bancaire(db: Session, type_credit_bancaire_id: int):
        logger.info(f"Deleting type_credit_bancaire id={type_credit_bancaire_id}")
        db_type_credit_bancaire = db.query(TypeCreditBancaire).filter(TypeCreditBancaire.id == type_credit_bancaire_id).first()
        if db_type_credit_bancaire:
            db.delete(db_type_credit_bancaire)
            db.commit()