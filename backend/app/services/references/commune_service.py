import logging
from typing import Any

from sqlalchemy import inspect, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.commune import Commune
from app.schemas.references.commune import CommuneCreate, CommuneUpdate
from app.utils.pagination import normalize_pagination
from app.utils.spatial import BBox


logger = logging.getLogger(__name__)

class CommuneService:
    @staticmethod
    def _get_column_names(db: Session) -> set[str]:
        try:
            inspector = inspect(db.get_bind())
            return {column["name"] for column in inspector.get_columns("communes")}
        except SQLAlchemyError:
            logger.exception("Failed to inspect communes columns")
            return set()

    @staticmethod
    def get_communes(db: Session, skip: int = 0, limit: int = 100) -> List[Commune]:
        skip, limit = normalize_pagination(skip, limit)
        logger.debug(f"DB query: get_communes skip={skip} limit={limit}")
        return db.query(Commune).order_by(Commune.id).offset(skip).limit(limit).all()

    @staticmethod
    def get_commune(db: Session, commune_id: int) -> Optional[Commune]:
        logger.debug(f"DB query: get_commune id={commune_id}")
        return db.query(Commune).filter(Commune.id == commune_id).first()

    @staticmethod
    def get_communes_by_wilaya(db: Session, wilaya_id: int) -> List[Commune]:
        logger.debug(f"DB query: get_communes_by_wilaya id={wilaya_id}")
        return db.query(Commune).filter(Commune.wilaya_id == wilaya_id).order_by(Commune.id).all()

    @staticmethod
    def get_communes_geojson(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        wilaya_id: int | None = None,
        bbox: BBox | None = None,
    ) -> dict[str, Any]:
        skip, limit = normalize_pagination(skip, limit)
        logger.debug(
            f"DB query: get_communes_geojson skip={skip} limit={limit} wilaya_id={wilaya_id} bbox={bbox}"
        )

        columns = CommuneService._get_column_names(db)
        if "geom" not in columns:
            logger.warning("Skipping communes geojson: geom column missing on communes table")
            return {"type": "FeatureCollection", "features": []}

        base_sql = """
            SELECT jsonb_build_object(
                'type', 'FeatureCollection',
                'features', COALESCE(jsonb_agg(feature), '[]'::jsonb)
            ) AS geojson
            FROM (
                SELECT jsonb_build_object(
                    'type', 'Feature',
                    'id', c.id,
                    'geometry', ST_AsGeoJSON(c.geom)::jsonb,
                    'properties', jsonb_build_object(
                        'id', c.id,
                        'wilaya_id', c.wilaya_id,
                        'nom_fr', c.nom_fr,
                        'nom_ar', c.nom_ar
                    )
                ) AS feature
                FROM communes c
                WHERE c.geom IS NOT NULL
                {wilaya_filter}
                ORDER BY c.id
                OFFSET :skip LIMIT :limit
            ) features;
        """

        params: dict[str, Any] = {"skip": skip, "limit": limit}
        filters: list[str] = []
        if wilaya_id is not None:
            filters.append("c.wilaya_id = :wilaya_id")
            params["wilaya_id"] = wilaya_id

        if bbox is not None:
            filters.append(
                "ST_Intersects(c.geom, ST_MakeEnvelope(:minx, :miny, :maxx, :maxy, 4326))"
            )
            params.update(
                {
                    "minx": bbox[0],
                    "miny": bbox[1],
                    "maxx": bbox[2],
                    "maxy": bbox[3],
                }
            )

        dynamic_filter = ""
        if filters:
            dynamic_filter = "AND " + " AND ".join(filters)

        stmt = text(base_sql.format(wilaya_filter=dynamic_filter))
        try:
            geojson = db.execute(stmt, params).scalar()
            return geojson or {"type": "FeatureCollection", "features": []}
        except SQLAlchemyError:
            logger.exception("Failed to build communes geojson")
            return {"type": "FeatureCollection", "features": []}

    @staticmethod
    def create_commune(db: Session, commune: CommuneCreate) -> Commune:
        logger.info("Creating commune")
        db_commune = Commune(**commune.model_dump())
        db.add(db_commune)
        db.commit()
        db.refresh(db_commune)
        return db_commune

    @staticmethod
    def update_commune(db: Session, commune_id: int, commune_update: CommuneUpdate) -> Optional[Commune]:
        logger.info(f"Updating commune id={commune_id}")
        db_commune = db.query(Commune).filter(Commune.id == commune_id).first()
        if db_commune:
            update_data = commune_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_commune, field, value)
            db.commit()
            db.refresh(db_commune)
        return db_commune

    @staticmethod
    def delete_commune(db: Session, commune_id: int) -> bool:
        logger.info(f"Deleting commune id={commune_id}")
        db_commune = db.query(Commune).filter(Commune.id == commune_id).first()
        if db_commune:
            db.delete(db_commune)
            db.commit()
            return True
        return False