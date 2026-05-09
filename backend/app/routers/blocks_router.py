import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.config.database import get_db
from app.core.rbac import is_privileged
from app.dependencies.auth import get_current_user
from app.models.auth.users import User
from app.schemas.exploitations.blocks import Block, BlockCreate, BlockUpdate
from app.services.blocks_service import BlocksService

router = APIRouter(prefix="/blocks", tags=["blocks"])
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[Block])
def get_blocks(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"GET blocks skip={skip} limit={limit}")
    privileged = is_privileged(db, current_user)
    blocks = BlocksService.get_blocks(
        db,
        skip=skip,
        limit=limit,
        owner_user_id=current_user.id,
        is_privileged=privileged,
    )
    return blocks


@router.get("/{block_id}", response_model=Block)
def get_block(
    block_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"GET block id={block_id}")
    privileged = is_privileged(db, current_user)
    db_block = BlocksService.get_block(
        db,
        block_id=block_id,
        owner_user_id=current_user.id,
        is_privileged=privileged,
    )
    if db_block is None:
        logger.warning(f"Block not found id={block_id}")
        raise HTTPException(status_code=404, detail="Block not found")
    return db_block


@router.get("/exploitation/{exploitation_id}", response_model=List[Block])
def get_blocks_by_exploitation(
    exploitation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"GET blocks for exploitation_id={exploitation_id}")
    privileged = is_privileged(db, current_user)
    return BlocksService.get_blocks_by_exploitation(
        db,
        exploitation_id,
        owner_user_id=current_user.id,
        is_privileged=privileged,
    )


@router.post("/", response_model=Block)
def create_block(
    block: BlockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info("POST create block")
    privileged = is_privileged(db, current_user)
    return BlocksService.create_block(
        db=db,
        block=block,
        owner_user_id=current_user.id,
        is_privileged=privileged,
    )


@router.put("/{block_id}", response_model=Block)
def update_block(
    block_id: int,
    block: BlockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"PUT update block id={block_id}")
    privileged = is_privileged(db, current_user)
    db_block = BlocksService.update_block(
        db,
        block_id=block_id,
        block_update=block,
        owner_user_id=current_user.id,
        is_privileged=privileged,
    )
    if db_block is None:
        logger.warning(f"Block not found for update id={block_id}")
        raise HTTPException(status_code=404, detail="Block not found")
    return db_block


@router.delete("/{block_id}")
def delete_block(
    block_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"DELETE block id={block_id}")
    privileged = is_privileged(db, current_user)
    deleted = BlocksService.delete_block(
        db,
        block_id=block_id,
        owner_user_id=current_user.id,
        is_privileged=privileged,
    )
    if not deleted:
        logger.warning(f"Block not found for deletion id={block_id}")
        raise HTTPException(status_code=404, detail="Block not found")
    return {"message": "Block deleted successfully"}