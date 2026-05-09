import logging
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.niveau_instruction import NiveauInstruction
from app.schemas.references.niveau_instruction import NiveauInstructionCreate, NiveauInstructionUpdate


logger = logging.getLogger(__name__)

class NiveauInstructionService:
    @staticmethod
    def get_niveau_instructions(db: Session, skip: int = 0, limit: int = 100) -> List[NiveauInstruction]:
        logger.debug(f"DB query: get_niveau_instructions")
        return db.query(NiveauInstruction).offset(skip).limit(limit).all()

    @staticmethod
    def get_niveau_instruction(db: Session, niveau_instruction_id: int) -> Optional[NiveauInstruction]:
        logger.debug(f"DB query: get_niveau_instruction id={niveau_instruction_id}")
        return db.query(NiveauInstruction).filter(NiveauInstruction.id == niveau_instruction_id).first()

    @staticmethod
    def create_niveau_instruction(db: Session, niveau_instruction: NiveauInstructionCreate) -> NiveauInstruction:
        logger.info("Creating niveau_instruction")
        db_niveau_instruction = NiveauInstruction(**niveau_instruction.model_dump())
        db.add(db_niveau_instruction)
        db.commit()
        db.refresh(db_niveau_instruction)
        return db_niveau_instruction

    @staticmethod
    def update_niveau_instruction(db: Session, niveau_instruction_id: int, niveau_instruction_update: NiveauInstructionUpdate) -> Optional[NiveauInstruction]:
        logger.info(f"Updating niveau_instruction id={niveau_instruction_id}")
        db_niveau_instruction = db.query(NiveauInstruction).filter(NiveauInstruction.id == niveau_instruction_id).first()
        if db_niveau_instruction:
            update_data = niveau_instruction_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_niveau_instruction, field, value)
            db.commit()
            db.refresh(db_niveau_instruction)
        return db_niveau_instruction

    @staticmethod
    def delete_niveau_instruction(db: Session, niveau_instruction_id: int) -> bool:
        logger.info(f"Deleting niveau_instruction id={niveau_instruction_id}")
        db_niveau_instruction = db.query(NiveauInstruction).filter(NiveauInstruction.id == niveau_instruction_id).first()
        if db_niveau_instruction:
            db.delete(db_niveau_instruction)
            db.commit()
            return True
        return False
