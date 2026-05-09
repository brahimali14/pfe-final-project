import logging

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.exploitations.exploitations import Exploitation
from app.models.exploitations.blocks import Block
from app.schemas.exploitations.blocks import BlockCreate, BlockUpdate
from app.services.audit_service import AuditService
from app.services.anomaly_service import AnomalyService
from app.utils.pagination import normalize_pagination

logger = logging.getLogger(__name__)


class BlocksService:
    @staticmethod
    def get_blocks(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        owner_user_id: int | None = None,
        is_privileged: bool = False,
    ) -> List[Block]:
        skip, limit = normalize_pagination(skip, limit)
        logger.debug(f"DB query: get_blocks skip={skip} limit={limit}")
        query = db.query(Block)
        if owner_user_id is not None and not is_privileged:
            query = query.filter(Block.created_by_user_id == owner_user_id)
        return query.order_by(Block.id).offset(skip).limit(limit).all()

    @staticmethod
    def get_block(
        db: Session,
        block_id: int,
        owner_user_id: int | None = None,
        is_privileged: bool = False,
    ) -> Optional[Block]:
        logger.debug(f"DB query: get_block id={block_id}")
        query = db.query(Block).filter(Block.id == block_id)
        if owner_user_id is not None and not is_privileged:
            query = query.filter(Block.created_by_user_id == owner_user_id)
        return query.first()

    @staticmethod
    def get_blocks_by_exploitation(
        db: Session,
        exploitation_id: int,
        owner_user_id: int | None = None,
        is_privileged: bool = False,
    ) -> List[Block]:
        logger.debug(f"DB query: get_blocks_by_exploitation exploitation_id={exploitation_id}")
        query = db.query(Block).filter(Block.exploitation_id == exploitation_id)
        if owner_user_id is not None and not is_privileged:
            query = query.filter(Block.created_by_user_id == owner_user_id)
        return query.order_by(Block.id).all()

    @staticmethod
    def create_block(
        db: Session,
        block: BlockCreate,
        owner_user_id: int,
        is_privileged: bool = False,
    ) -> Block:
        logger.info("Creating block")
        try:
            exploitation = db.query(Exploitation).filter(Exploitation.id == block.exploitation_id).first()
            if exploitation is None:
                raise HTTPException(status_code=400, detail="Exploitation not found")
            if not is_privileged and exploitation.created_by_user_id != owner_user_id:
                raise HTTPException(status_code=403, detail="Insufficient permissions")

            db_block = Block(**block.model_dump(), created_by_user_id=owner_user_id)
            db.add(db_block)
            db.flush()
            AuditService.log_mutation(
                db=db,
                entity_type="block",
                entity_id=db_block.id,
                action="create",
                user_id=owner_user_id,
                before_data=None,
                after_data=AuditService.model_to_dict(db_block),
            )
            AnomalyService.detect_anomalies(db=db, exploitation_id=db_block.exploitation_id)
            db.commit()
            db.refresh(db_block)
            logger.info(f"Block created id={db_block.id}")
            return db_block
        except IntegrityError as exc:
            db.rollback()
            logger.warning("Block creation failed with integrity error", exc_info=True)
            raise HTTPException(status_code=400, detail="Invalid block data") from exc
        except Exception:
            db.rollback()
            logger.error("Error creating block", exc_info=True)
            raise

    @staticmethod
    def update_block(
        db: Session,
        block_id: int,
        block_update: BlockUpdate,
        owner_user_id: int | None = None,
        is_privileged: bool = False,
    ) -> Optional[Block]:
        logger.info(f"Updating block id={block_id}")
        try:
            query = db.query(Block).filter(Block.id == block_id)
            if owner_user_id is not None and not is_privileged:
                query = query.filter(Block.created_by_user_id == owner_user_id)
            db_block = query.first()
            if db_block:
                before_data = AuditService.model_to_dict(db_block)
                update_data = block_update.model_dump(exclude_unset=True)
                if "exploitation_id" in update_data:
                    exploitation = db.query(Exploitation).filter(Exploitation.id == update_data["exploitation_id"]).first()
                    if exploitation is None:
                        raise HTTPException(status_code=400, detail="Exploitation not found")
                    if not is_privileged and exploitation.created_by_user_id != owner_user_id:
                        raise HTTPException(status_code=403, detail="Insufficient permissions")
                for field, value in update_data.items():
                    setattr(db_block, field, value)
                AuditService.log_mutation(
                    db=db,
                    entity_type="block",
                    entity_id=db_block.id,
                    action="update",
                    user_id=owner_user_id,
                    before_data=before_data,
                    after_data=AuditService.model_to_dict(db_block),
                )
                AnomalyService.detect_anomalies(db=db, exploitation_id=db_block.exploitation_id)
                db.commit()
                db.refresh(db_block)
                logger.info(f"Block updated id={block_id} fields={list(update_data.keys())}")
            else:
                logger.warning(f"Block not found for update id={block_id}")
            return db_block
        except IntegrityError as exc:
            db.rollback()
            logger.warning(f"Block update failed with integrity error id={block_id}", exc_info=True)
            raise HTTPException(status_code=400, detail="Invalid block data") from exc
        except Exception:
            db.rollback()
            logger.error(f"Error updating block id={block_id}", exc_info=True)
            raise

    @staticmethod
    def delete_block(
        db: Session,
        block_id: int,
        owner_user_id: int | None = None,
        is_privileged: bool = False,
    ) -> bool:
        logger.info(f"Deleting block id={block_id}")
        try:
            query = db.query(Block).filter(Block.id == block_id)
            if owner_user_id is not None and not is_privileged:
                query = query.filter(Block.created_by_user_id == owner_user_id)
            db_block = query.first()
            if db_block:
                exploitation_id = db_block.exploitation_id
                before_data = AuditService.model_to_dict(db_block)
                db.delete(db_block)
                AuditService.log_mutation(
                    db=db,
                    entity_type="block",
                    entity_id=block_id,
                    action="delete",
                    user_id=owner_user_id,
                    before_data=before_data,
                    after_data=None,
                )
                db.flush()
                AnomalyService.detect_anomalies(db=db, exploitation_id=exploitation_id)
                db.commit()
                logger.info(f"Block deleted id={block_id}")
                return True
            logger.warning(f"Block not found for deletion id={block_id}")
            return False
        except Exception:
            db.rollback()
            logger.error(f"Error deleting block id={block_id}", exc_info=True)
            raise