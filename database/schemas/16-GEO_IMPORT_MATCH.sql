-- 16-GEO_IMPORT_MATCH.sql
-- Purpose: populate wilayas.geom and communes.geom from staging GeoJSON tables
-- Expected staging tables (loaded beforehand by ogr2ogr):
--   staging.raw_wilayas (geom + source attributes)
--   staging.raw_communes (geom + source attributes)

BEGIN;

CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS unaccent;
CREATE SCHEMA IF NOT EXISTS staging;

-- Normalize names for resilient matching (accents, spaces, punctuation).
CREATE OR REPLACE FUNCTION public.norm_txt(v text)
RETURNS text
LANGUAGE sql
IMMUTABLE
AS $$
SELECT regexp_replace(lower(unaccent(coalesce(v, ''))), '[^a-z0-9]+', '', 'g');
$$;

-- Resolve wilaya code from multiple possible source schemas.
CREATE OR REPLACE FUNCTION public.norm_wilaya_code(props jsonb)
RETURNS text
LANGUAGE sql
IMMUTABLE
AS $$
SELECT CASE
    WHEN nullif(props->>'CC_1', '') IS NOT NULL THEN lpad(((props->>'CC_1')::int)::text, 2, '0')
    WHEN nullif(regexp_replace(coalesce(props->>'ADM1_PCODE', ''), '\\D', '', 'g'), '') IS NOT NULL
        THEN lpad((regexp_replace(props->>'ADM1_PCODE', '\\D', '', 'g')::int)::text, 2, '0')
    WHEN nullif(regexp_replace(coalesce(props->>'ADM1_CODE', ''), '\\D', '', 'g'), '') IS NOT NULL
        THEN lpad((regexp_replace(props->>'ADM1_CODE', '\\D', '', 'g')::int)::text, 2, '0')
    WHEN coalesce(props->>'GID_1', '') ~ '\\.[0-9]+_'
        THEN lpad(((regexp_match(props->>'GID_1', '\\.([0-9]+)_'))[1]::int)::text, 2, '0')
    ELSE NULL
END;
$$;

-- Build valid multipolygon in SRID 4326.
CREATE OR REPLACE FUNCTION public.to_valid_mp_4326(g geometry)
RETURNS geometry
LANGUAGE sql
IMMUTABLE
AS $$
SELECT ST_Multi(
    ST_CollectionExtract(
        ST_MakeValid(
            CASE
                WHEN g IS NULL THEN NULL
                WHEN ST_SRID(g) = 4326 THEN g
                WHEN ST_SRID(g) = 0 THEN ST_SetSRID(g, 4326)
                ELSE ST_Transform(g, 4326)
            END
        ),
        3
    )
);
$$;

-- -----------------------------
-- 1) Update wilayas.geom
-- -----------------------------
WITH src AS (
    SELECT
        public.norm_wilaya_code(to_jsonb(r)) AS code,
        public.to_valid_mp_4326(r.geom) AS geom
    FROM staging.raw_wilayas r
), dedup AS (
    SELECT code, geom,
           row_number() OVER (PARTITION BY code ORDER BY ST_Area(geom::geography) DESC NULLS LAST) AS rn
    FROM src
    WHERE code IS NOT NULL AND geom IS NOT NULL
)
UPDATE wilayas w
SET geom = d.geom
FROM dedup d
WHERE d.rn = 1
  AND w.code = d.code;

-- -----------------------------
-- 2) Update communes.geom
-- -----------------------------
WITH src AS (
    SELECT
        public.norm_wilaya_code(to_jsonb(r)) AS wilaya_code,
        coalesce(
            nullif(to_jsonb(r)->>'NAME_2', ''),
            nullif(to_jsonb(r)->>'ADM2_FR', ''),
            nullif(to_jsonb(r)->>'ADM2_EN', ''),
            nullif(to_jsonb(r)->>'ADM2_NAME', ''),
            nullif(to_jsonb(r)->>'shapeName', ''),
            nullif(to_jsonb(r)->>'name', '')
        ) AS commune_name,
        public.to_valid_mp_4326(r.geom) AS geom
    FROM staging.raw_communes r
), keyed AS (
    SELECT
        wilaya_code,
        commune_name,
        public.norm_txt(commune_name) AS commune_key,
        geom
    FROM src
    WHERE wilaya_code IS NOT NULL
      AND commune_name IS NOT NULL
      AND geom IS NOT NULL
), dedup AS (
    SELECT wilaya_code, commune_key, geom,
           row_number() OVER (
               PARTITION BY wilaya_code, commune_key
               ORDER BY ST_Area(geom::geography) DESC NULLS LAST
           ) AS rn
    FROM keyed
)
UPDATE communes c
SET geom = d.geom
FROM dedup d
JOIN wilayas w ON w.id = c.wilaya_id
WHERE d.rn = 1
  AND w.code = d.wilaya_code
  AND public.norm_txt(c.nom_fr) = d.commune_key;

COMMIT;

-- -----------------------------
-- 3) Quality checks
-- -----------------------------

-- Coverage summary
SELECT
  (SELECT count(*) FROM wilayas) AS wilayas_total,
  (SELECT count(*) FROM wilayas WHERE geom IS NOT NULL) AS wilayas_with_geom,
  (SELECT count(*) FROM wilayas WHERE geom IS NULL) AS wilayas_without_geom,
  (SELECT count(*) FROM communes) AS communes_total,
  (SELECT count(*) FROM communes WHERE geom IS NOT NULL) AS communes_with_geom,
  (SELECT count(*) FROM communes WHERE geom IS NULL) AS communes_without_geom;

-- Missing wilayas geometry (typically 49..58 if source is 48 wilayas)
SELECT code, nom_fr
FROM wilayas
WHERE geom IS NULL
ORDER BY code;

-- Missing communes geometry by wilaya
SELECT w.code, w.nom_fr, count(*) AS communes_missing_geom
FROM communes c
JOIN wilayas w ON w.id = c.wilaya_id
WHERE c.geom IS NULL
GROUP BY w.code, w.nom_fr
ORDER BY communes_missing_geom DESC, w.code;

-- Invalid geometries
SELECT
  (SELECT count(*) FROM wilayas WHERE geom IS NOT NULL AND NOT ST_IsValid(geom)) AS invalid_wilayas_geom,
  (SELECT count(*) FROM communes WHERE geom IS NOT NULL AND NOT ST_IsValid(geom)) AS invalid_communes_geom;
