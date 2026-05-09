import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.schemas.references.type_animal import TypeAnimal, TypeAnimalCreate, TypeAnimalUpdate
from app.services.references.type_animal_service import TypeAnimalService

router = APIRouter(prefix="/type_animals", tags=["type_animals"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[TypeAnimal])
def get_type_animals(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_animals")
    type_animals = TypeAnimalService.get_type_animals(db, skip=skip, limit=limit)
    return type_animals


@router.get("/{type_animal_id}", response_model=TypeAnimal)
def get_type_animal(type_animal_id: int, db: Session = Depends(get_db)):
    logger.info(f"GET get_type_animal")
    db_type_animal = TypeAnimalService.get_type_animal(db, type_animal_id=type_animal_id)
    if db_type_animal is None:
        raise HTTPException(status_code=404, detail="TypeAnimal not found")
    return db_type_animal


@router.post("/", response_model=TypeAnimal)
def create_type_animal(type_animal: TypeAnimalCreate, db: Session = Depends(get_db)):
    logger.info(f"POST create_type_animal")
    return TypeAnimalService.create_type_animal(db=db, type_animal=type_animal)


@router.put("/{type_animal_id}", response_model=TypeAnimal)
def update_type_animal(type_animal_id: int, type_animal: TypeAnimalUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT update_type_animal")
    db_type_animal = TypeAnimalService.update_type_animal(db, type_animal_id=type_animal_id, type_animal_update=type_animal)
    if db_type_animal is None:
        raise HTTPException(status_code=404, detail="TypeAnimal not found")
    return db_type_animal


@router.delete("/{type_animal_id}")
def delete_type_animal(type_animal_id: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE delete_type_animal")
    success = TypeAnimalService.delete_type_animal(db, type_animal_id=type_animal_id)
    if not success:
        raise HTTPException(status_code=404, detail="TypeAnimal not found")
    return {"message": "TypeAnimal deleted successfully"}
