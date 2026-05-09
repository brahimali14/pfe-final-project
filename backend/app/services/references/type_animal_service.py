import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.type_animal import TypeAnimal
from app.schemas.references.type_animal import TypeAnimalCreate, TypeAnimalUpdate


logger = logging.getLogger(__name__)

class TypeAnimalService:
    @staticmethod
    def get_type_animals(db: Session, skip: int = 0, limit: int = 100) -> List[TypeAnimal]:
        logger.debug(f"DB query: get_type_animals")
        return db.query(TypeAnimal).offset(skip).limit(limit).all()

    @staticmethod
    def get_type_animal(db: Session, type_animal_id: int) -> Optional[TypeAnimal]:
        logger.debug(f"DB query: get_type_animal id={type_animal_id}")
        return db.query(TypeAnimal).filter(TypeAnimal.id == type_animal_id).first()

    @staticmethod
    def create_type_animal(db: Session, type_animal: TypeAnimalCreate) -> TypeAnimal:
        logger.info("Creating type_animal")
        db_type_animal = TypeAnimal(**type_animal.model_dump())
        db.add(db_type_animal)
        db.commit()
        db.refresh(db_type_animal)
        return db_type_animal

    @staticmethod
    def update_type_animal(db: Session, type_animal_id: int, type_animal_update: TypeAnimalUpdate) -> Optional[TypeAnimal]:
        logger.info(f"Updating type_animal id={type_animal_id}")
        db_type_animal = db.query(TypeAnimal).filter(TypeAnimal.id == type_animal_id).first()
        if db_type_animal:
            update_data = type_animal_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_type_animal, field, value)
            db.commit()
            db.refresh(db_type_animal)
        return db_type_animal

    @staticmethod
    def delete_type_animal(db: Session, type_animal_id: int) -> bool:
        logger.info(f"Deleting type_animal id={type_animal_id}")
        db_type_animal = db.query(TypeAnimal).filter(TypeAnimal.id == type_animal_id).first()
        if db_type_animal:
            db.delete(db_type_animal)
            db.commit()
            return True
        return False
