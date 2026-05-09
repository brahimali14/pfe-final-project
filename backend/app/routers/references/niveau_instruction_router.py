import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.niveau_instruction import NiveauInstruction, NiveauInstructionCreate, NiveauInstructionUpdate
from app.services.references.niveau_instruction_service import NiveauInstructionService

router = APIRouter(prefix="/niveau_instructions", tags=["niveau_instructions"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[NiveauInstruction])
def get_niveau_instructions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_niveau_instructions")
    niveau_instructions = NiveauInstructionService.get_niveau_instructions(db, skip=skip, limit=limit)
    return niveau_instructions


@router.get("/{niveau_instruction_id}", response_model=NiveauInstruction)
def get_niveau_instruction(niveau_instruction_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_niveau_instruction")
    db_niveau_instruction = NiveauInstructionService.get_niveau_instruction(db, niveau_instruction_id=niveau_instruction_id)
    if db_niveau_instruction is None:
        raise HTTPException(status_code=404, detail="NiveauInstruction not found")
    return db_niveau_instruction


@router.post("/", response_model=NiveauInstruction)
def create_niveau_instruction(niveau_instruction: NiveauInstructionCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_niveau_instruction")
    return NiveauInstructionService.create_niveau_instruction(db=db, niveau_instruction=niveau_instruction)


@router.put("/{niveau_instruction_id}", response_model=NiveauInstruction)
def update_niveau_instruction(niveau_instruction_id: int, niveau_instruction: NiveauInstructionUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_niveau_instruction")
    db_niveau_instruction = NiveauInstructionService.update_niveau_instruction(db, niveau_instruction_id=niveau_instruction_id, niveau_instruction_update=niveau_instruction)
    if db_niveau_instruction is None:
        raise HTTPException(status_code=404, detail="NiveauInstruction not found")
    return db_niveau_instruction


@router.delete("/{niveau_instruction_id}")
def delete_niveau_instruction(niveau_instruction_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_niveau_instruction")
    success = NiveauInstructionService.delete_niveau_instruction(db, niveau_instruction_id=niveau_instruction_id)
    if not success:
        raise HTTPException(status_code=404, detail="NiveauInstruction not found")
    return {"message": "NiveauInstruction deleted successfully"}
