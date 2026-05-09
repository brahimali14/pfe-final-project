\encoding UTF8
\set ON_ERROR_STOP on

DROP TABLE IF EXISTS communes CASCADE;
DROP TABLE IF EXISTS wilayas CASCADE;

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

CREATE TABLE wilayas (
    id SERIAL PRIMARY KEY,
    code VARCHAR(10) UNIQUE NOT NULL,
    nom_fr VARCHAR(150) NOT NULL,
    nom_ar VARCHAR(150),
    geom GEOMETRY(MULTIPOLYGON,4326)
);

CREATE TABLE communes (
    id SERIAL PRIMARY KEY,
    wilaya_id INT NOT NULL,
    nom_fr VARCHAR(150) NOT NULL,
    nom_ar VARCHAR(150),
    geom GEOMETRY(MULTIPOLYGON,4326),

    CONSTRAINT fk_commune_wilaya
        FOREIGN KEY (wilaya_id)
        REFERENCES wilayas(id)
        ON DELETE CASCADE
);

CREATE INDEX idx_communes_wilaya ON communes(wilaya_id);
CREATE INDEX idx_wilayas_geom ON wilayas USING GIST (geom);
CREATE INDEX idx_communes_geom ON communes USING GIST (geom);

INSERT INTO wilayas(code, nom_fr, nom_ar) VALUES
('01','Adrar','أدرار'),
('02','Chlef','الشلف'),
('03','Laghouat','الأغواط'),
('04','Oum El Bouaghi','أم البواقي'),
('05','Batna','باتنة'),
('06','Béjaïa','بجاية'),
('07','Biskra','بسكرة'),
('08','Béchar','بشار'),
('09','Blida','البليدة'),
('10','Bouira','البويرة'),
('11','Tamanrasset','تمنراست'),
('12','Tébessa','تبسة'),
('13','Tlemcen','تلمسان'),
('14','Tiaret','تيارت'),
('15','Tizi Ouzou','تيزي وزو'),
('16','Alger','الجزائر'),
('17','Djelfa','الجلفة'),
('18','Jijel','جيجل'),
('19','Sétif','سطيف'),
('20','Saïda','سعيدة'),
('21','Skikda','سكيكدة'),
('22','Sidi Bel Abbès','سيدي بلعباس'),
('23','Annaba','عنابة'),
('24','Guelma','قالمة'),
('25','Constantine','قسنطينة'),
('26','Médéa','المدية'),
('27','Mostaganem','مستغانم'),
('28','M''Sila','المسيلة'),
('29','Mascara','معسكر'),
('30','Ouargla','ورقلة'),
('31','Oran','وهران'),
('32','El Bayadh','البيض'),
('33','Illizi','إليزي'),
('34','Bordj Bou Arréridj','برج بوعريريج'),
('35','Boumerdès','بومرداس'),
('36','El Tarf','الطارف'),
('37','Tindouf','تندوف'),
('38','Tissemsilt','تيسمسيلت'),
('39','El Oued','الوادي'),
('40','Khenchela','خنشلة'),
('41','Souk Ahras','سوق أهراس'),
('42','Tipaza','تيبازة'),
('43','Mila','ميلة'),
('44','Aïn Defla','عين الدفلى'),
('45','Naâma','النعامة'),
('46','Aïn Témouchent','عين تموشنت'),
('47','Ghardaïa','غرداية'),
('48','Relizane','غليزان'),
('49','Timimoun','تيميمون'),
('50','Bordj Badji Mokhtar','برج باجي مختار'),
('51','Ouled Djellal','أولاد جلال'),
('52','Béni Abbès','بني عباس'),
('53','In Salah','عين صالح'),
('54','In Guezzam','عين قزام'),
('55','Touggourt','تقرت'),
('56','Djanet','جانت'),
('57','El M''Ghair','المغير'),
('58','El Menia','المنيعة');

-- Communes and geometries are auto-imported if staging.raw_communes / staging.raw_wilayas exist.

DO $$
BEGIN
    IF to_regclass('staging.raw_wilayas') IS NOT NULL THEN
        EXECUTE $sql$
            WITH src AS (
                SELECT
                    public.norm_wilaya_code(to_jsonb(r)) AS code,
                    public.to_valid_mp_4326(r.geom) AS geom
                FROM staging.raw_wilayas r
            ), dedup AS (
                SELECT
                    code,
                    geom,
                    row_number() OVER (
                        PARTITION BY code
                        ORDER BY ST_Area(geom::geography) DESC NULLS LAST
                    ) AS rn
                FROM src
                WHERE code IS NOT NULL AND geom IS NOT NULL
            )
            UPDATE wilayas w
            SET geom = d.geom
            FROM dedup d
            WHERE d.rn = 1
              AND w.code = d.code
        $sql$;
    ELSE
        RAISE NOTICE 'staging.raw_wilayas not found: wilaya geometries not imported.';
    END IF;
END
$$;

DO $$
BEGIN
    IF to_regclass('staging.raw_communes') IS NOT NULL THEN
        EXECUTE $sql$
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
            ORDER BY w.code, d.nom_fr
        $sql$;
    ELSE
        RAISE NOTICE 'staging.raw_communes not found: communes not imported.';
    END IF;
END
$$;

-- Quality summary
SELECT
  (SELECT count(*) FROM wilayas) AS wilayas_total,
  (SELECT count(*) FROM wilayas WHERE geom IS NOT NULL) AS wilayas_with_geom,
  (SELECT count(*) FROM communes) AS communes_total,
  (SELECT count(*) FROM communes WHERE geom IS NOT NULL) AS communes_with_geom;


  SELECT * FROM wilayas;