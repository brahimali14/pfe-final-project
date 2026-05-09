-- 17-IMPORT_COMMUNES_FROM_GEOJSON.sql
-- Purpose: replace partial hardcoded communes inserts with a full import from staging.raw_communes
-- Prerequisites:
--   1) wilayas table already loaded from 3-GEOGRAPHIE.sql
--   2) staging.raw_communes loaded from GeoJSON (via import_geo_pipeline.ps1 or other loader)
-- Notes:
--   - This script rebuilds communes from the GeoJSON source for all wilayas present in the source.
--   - If the GeoJSON only covers 48 wilayas, communes for 49..58 will not be inserted.

BEGIN;

CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS unaccent;
CREATE SCHEMA IF NOT EXISTS staging;

CREATE OR REPLACE FUNCTION public.norm_txt(v text)
RETURNS text
LANGUAGE sql
IMMUTABLE
AS $$
SELECT regexp_replace(lower(unaccent(coalesce(v, ''))), '[^a-z0-9]+', '', 'g');
$$;

CREATE OR REPLACE FUNCTION public.norm_wilaya_code(props jsonb)
RETURNS text
LANGUAGE sql
IMMUTABLE
AS $$
SELECT CASE
    WHEN nullif(props->>'CC_1', '') IS NOT NULL THEN lpad(((props->>'CC_1')::int)::text, 2, '0')
    WHEN nullif(props->>'ADM1_PCODE', '') IS NOT NULL
        THEN lpad((regexp_replace(props->>'ADM1_PCODE', '\\D', '', 'g')::int)::text, 2, '0')
    WHEN nullif(props->>'ADM1_CODE', '') IS NOT NULL
        THEN lpad((regexp_replace(props->>'ADM1_CODE', '\\D', '', 'g')::int)::text, 2, '0')
    WHEN coalesce(props->>'GID_1', '') ~ '\\.[0-9]+_'
        THEN lpad(((regexp_match(props->>'GID_1', '\\.([0-9]+)_'))[1]::int)::text, 2, '0')
    ELSE NULL
END;
$$;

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

TRUNCATE TABLE communes RESTART IDENTITY CASCADE;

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
        ) AS nom_fr,
        coalesce(
            nullif(to_jsonb(r)->>'NL_NAME_2', ''),
            nullif(to_jsonb(r)->>'ADM2_AR', ''),
            nullif(to_jsonb(r)->>'name_ar', '')
        ) AS nom_ar,
        public.to_valid_mp_4326(r.geom) AS geom
    FROM staging.raw_communes r
), cleaned AS (
    SELECT
        wilaya_code,
        nom_fr,
        nullif(nom_ar, '') AS nom_ar,
        public.norm_txt(nom_fr) AS commune_key,
        geom
    FROM src
    WHERE wilaya_code IS NOT NULL
      AND nom_fr IS NOT NULL
      AND geom IS NOT NULL
), dedup AS (
    SELECT
        wilaya_code,
        nom_fr,
        nom_ar,
        commune_key,
        geom,
        row_number() OVER (
            PARTITION BY wilaya_code, commune_key
            ORDER BY ST_Area(geom::geography) DESC NULLS LAST, nom_fr
        ) AS rn
    FROM cleaned
)
INSERT INTO communes (wilaya_id, nom_fr, nom_ar, geom)
SELECT
    w.id,
    d.nom_fr,
    d.nom_ar,
    d.geom
FROM dedup d
JOIN wilayas w ON w.code = d.wilaya_code
WHERE d.rn = 1
ORDER BY w.code, d.nom_fr;

COMMIT;

-- Coverage summary
SELECT
  (SELECT count(*) FROM wilayas) AS wilayas_total,
  (SELECT count(*) FROM communes) AS communes_total,
  (SELECT count(*) FROM communes WHERE geom IS NOT NULL) AS communes_with_geom,
  (SELECT count(*) FROM communes WHERE geom IS NOT NULL AND NOT ST_IsValid(geom)) AS invalid_communes_geom;

-- Communes count by wilaya
SELECT w.code, w.nom_fr, count(c.id) AS communes_count
FROM wilayas w
LEFT JOIN communes c ON c.wilaya_id = w.id
GROUP BY w.code, w.nom_fr
ORDER BY w.code;
