import logging
from typing import Any

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.references.wilaya import Wilaya
from app.schemas.references.wilaya import WilayaCreate, WilayaUpdate
from app.utils.pagination import normalize_pagination
from app.utils.spatial import BBox


logger = logging.getLogger(__name__)

class WilayaService:
    @staticmethod
    def _get_column_names(db: Session) -> set[str]:
        """
        Return the set of column names for the wilayas table.

        Uses information_schema instead of SQLAlchemy's ORM inspector to avoid
        SAWarning: "Did not recognize type 'geometry'" — the PostGIS geometry
        type is unknown to SQLAlchemy's reflection layer without GeoAlchemy2.
        """
        try:
            rows = db.execute(
                text(
                    "SELECT column_name "
                    "FROM information_schema.columns "
                    "WHERE table_name = 'wilayas'"
                )
            ).fetchall()
            return {row[0] for row in rows}
        except SQLAlchemyError:
            logger.exception("Failed to inspect wilayas columns")
            return set()

    @staticmethod
    def get_wilayas(db: Session, skip: int = 0, limit: int = 100) -> List[Wilaya]:
        skip, limit = normalize_pagination(skip, limit)
        logger.debug(f"DB query: get_wilayas skip={skip} limit={limit}")
        return db.query(Wilaya).order_by(Wilaya.id).offset(skip).limit(limit).all()

    @staticmethod
    def get_wilayas_geojson(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        bbox: BBox | None = None,
    ) -> dict[str, Any]:
        skip, limit = normalize_pagination(skip, limit)
        logger.debug(f"DB query: get_wilayas_geojson skip={skip} limit={limit} bbox={bbox}")

        columns = WilayaService._get_column_names(db)
        if "geom" not in columns:
            logger.warning("Skipping wilayas geojson: geom column missing on wilayas table")
            return {"type": "FeatureCollection", "features": []}

        bbox_filter = ""
        params: dict[str, Any] = {"skip": skip, "limit": limit}
        if bbox is not None:
            bbox_filter = (
                "AND ST_Intersects(w.geom, ST_MakeEnvelope(:minx, :miny, :maxx, :maxy, 4326))"
            )
            params.update(
                {
                    "minx": bbox[0],
                    "miny": bbox[1],
                    "maxx": bbox[2],
                    "maxy": bbox[3],
                }
            )

        stmt = text(
            """
            SELECT jsonb_build_object(
                'type', 'FeatureCollection',
                'features', COALESCE(jsonb_agg(feature), '[]'::jsonb)
            ) AS geojson
            FROM (
                SELECT jsonb_build_object(
                    'type', 'Feature',
                    'id', w.id,
                    'geometry', ST_AsGeoJSON(w.geom)::jsonb,
                    'properties', jsonb_build_object(
                        'id', w.id,
                        'code', w.code,
                        'nom_fr', w.nom_fr,
                        'nom_ar', w.nom_ar
                    )
                ) AS feature
                FROM wilayas w
                WHERE w.geom IS NOT NULL
                {bbox_filter}
                ORDER BY w.id
                OFFSET :skip LIMIT :limit
            ) features;
            """
            .format(bbox_filter=bbox_filter)
        )
        try:
            geojson = db.execute(stmt, params).scalar()
            return geojson or {"type": "FeatureCollection", "features": []}
        except SQLAlchemyError:
            logger.exception("Failed to build wilayas geojson")
            return {"type": "FeatureCollection", "features": []}

    @staticmethod
    def get_wilaya(db: Session, wilaya_id: int) -> Optional[Wilaya]:
        logger.debug(f"DB query: get_wilaya id={wilaya_id}")
        return db.query(Wilaya).filter(Wilaya.id == wilaya_id).first()

    @staticmethod
    def get_wilaya_by_code(db: Session, code: str) -> Optional[Wilaya]:
        logger.debug(f"DB query: get_wilaya_by_code")
        return db.query(Wilaya).filter(Wilaya.code == code).first()

    @staticmethod
    def create_wilaya(db: Session, wilaya: WilayaCreate) -> Wilaya:
        logger.info("Creating wilaya")
        db_wilaya = Wilaya(**wilaya.model_dump())
        db.add(db_wilaya)
        db.commit()
        db.refresh(db_wilaya)
        return db_wilaya

    @staticmethod
    def update_wilaya(db: Session, wilaya_id: int, wilaya_update: WilayaUpdate) -> Optional[Wilaya]:
        logger.info(f"Updating wilaya id={wilaya_id}")
        db_wilaya = db.query(Wilaya).filter(Wilaya.id == wilaya_id).first()
        if db_wilaya:
            update_data = wilaya_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_wilaya, field, value)
            db.commit()
            db.refresh(db_wilaya)
        return db_wilaya

    @staticmethod
    def delete_wilaya(db: Session, wilaya_id: int) -> bool:
        logger.info(f"Deleting wilaya id={wilaya_id}")
        db_wilaya = db.query(Wilaya).filter(Wilaya.id == wilaya_id).first()
        if db_wilaya:
            db.delete(db_wilaya)
            db.commit()
            return True
        return False