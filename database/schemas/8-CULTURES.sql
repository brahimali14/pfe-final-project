DROP TABLE IF EXISTS superficies CASCADE;
DROP TABLE IF EXISTS cultures CASCADE;
DROP TABLE IF EXISTS arbres CASCADE;

CREATE TABLE superficies(
 recensement_id INT,
 type_superficie_id INT,
 surface_sec DECIMAL(12,2),
 surface_irrigue DECIMAL(12,2),

 PRIMARY KEY (recensement_id, type_superficie_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_superficie_id)
 REFERENCES type_superficie(id)
);

CREATE TABLE cultures(
 recensement_id INT,
 type_culture_id INT,
 surface_sec DECIMAL(12,2),
 surface_irrigue DECIMAL(12,2),
 surface_intercalaire DECIMAL(12,2),

 PRIMARY KEY (recensement_id, type_culture_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_culture_id)
 REFERENCES type_culture(id)
);

CREATE TABLE arbres(
 recensement_id INT,
 type_arbre_id INT,
 nombre INT,

 PRIMARY KEY (recensement_id, type_arbre_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_arbre_id)
 REFERENCES type_arbre(id)
);

INSERT INTO superficies VALUES
(1,1,20,5),
(1,2,10,0),
(1,3,3,0);

INSERT INTO cultures VALUES
(1,1,10,2,0),
(1,2,5,1,0),
(1,3,4,0,0);

INSERT INTO arbres VALUES
(1,1,120),
(1,2,50),
(1,3,30);

CREATE OR REPLACE FUNCTION get_superficies(
    lang TEXT,
    rec_id INT
)
RETURNS TABLE(

 type_superficie TEXT,
 surface_sec DECIMAL,
 surface_irrigue DECIMAL

)
LANGUAGE SQL
AS
$$

SELECT

CASE
WHEN lang='ar' THEN ts.nom_ar
ELSE ts.nom_fr
END,

s.surface_sec,
s.surface_irrigue

FROM superficies s

JOIN type_superficie ts
ON ts.id = s.type_superficie_id

WHERE s.recensement_id = rec_id

ORDER BY ts.id;

$$;

CREATE OR REPLACE FUNCTION get_cultures(
    lang TEXT,
    rec_id INT
)
RETURNS TABLE(

 culture TEXT,
 surface_sec DECIMAL,
 surface_irrigue DECIMAL,
 surface_intercalaire DECIMAL

)
LANGUAGE SQL
AS
$$

SELECT

CASE
WHEN lang='ar' THEN tc.nom_ar
ELSE tc.nom_fr
END,

c.surface_sec,
c.surface_irrigue,
c.surface_intercalaire

FROM cultures c

JOIN type_culture tc
ON tc.id = c.type_culture_id

WHERE c.recensement_id = rec_id

ORDER BY tc.id;

$$;

CREATE OR REPLACE FUNCTION get_arbres(
    lang TEXT,
    rec_id INT
)
RETURNS TABLE(

 arbre TEXT,
 nombre INT

)
LANGUAGE SQL
AS
$$

SELECT

CASE
WHEN lang='ar' THEN ta.nom_ar
ELSE ta.nom_fr
END,

a.nombre

FROM arbres a

JOIN type_arbre ta
ON ta.id = a.type_arbre_id

WHERE a.recensement_id = rec_id

ORDER BY ta.id;

$$;

SELECT * FROM get_superficies('ar',1);
SELECT * FROM get_cultures('ar',1);
SELECT * FROM get_arbres('ar',1);