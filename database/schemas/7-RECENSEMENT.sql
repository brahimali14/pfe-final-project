DROP TABLE IF EXISTS recensements CASCADE;
DROP TABLE IF EXISTS recensement_campagne CASCADE;
DROP TABLE IF EXISTS recensement_status CASCADE;

CREATE TABLE recensement_campagne(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150),
 annee INT NOT NULL UNIQUE,
 date_debut DATE,
 date_fin DATE
);

CREATE TABLE recensements(
 id SERIAL PRIMARY KEY,
 campagne_id INT NOT NULL,
 exploitation_id INT NOT NULL,
 recenseur_id INT,
 controleur_id INT,
 date_recensement DATE,
 date_controle DATE,
 status_id INT,

 CONSTRAINT fk_recensement_campagne
 FOREIGN KEY(campagne_id)
 REFERENCES recensement_campagne(id),

 CONSTRAINT fk_recensement_exploitation
 FOREIGN KEY(exploitation_id)
 REFERENCES exploitations(id),

 CONSTRAINT fk_recensement_recenseur
 FOREIGN KEY(recenseur_id)
 REFERENCES users(id),

 CONSTRAINT fk_recensement_controleur
 FOREIGN KEY(controleur_id)
 REFERENCES users(id),

 CONSTRAINT fk_recensement_status
 FOREIGN KEY(status_id)
 REFERENCES recensement_status(id),

 CONSTRAINT unique_recensement
 UNIQUE(campagne_id, exploitation_id)
);

INSERT INTO recensement_campagne(
 nom_fr,
 nom_ar,
 annee,
 date_debut,
 date_fin
)
VALUES
(
'Recensement Agricole 2025',
'الإحصاء الفلاحي 2025',
2025,
'2025-01-01',
'2025-12-31'
);

INSERT INTO recensements(
 campagne_id,
 exploitation_id,
 recenseur_id,
 controleur_id,
 date_recensement,
 status_id
)
VALUES
(1,1,2,NULL,'2025-03-01',2),
(1,2,2,NULL,'2025-03-02',2),
(1,3,3,NULL,'2025-03-03',2),
(1,4,3,NULL,'2025-03-04',2);

CREATE OR REPLACE FUNCTION get_recensements(lang TEXT)
RETURNS TABLE(

 id INT,

 campagne TEXT,
 annee INT,

 exploitation TEXT,
 exploitant TEXT,

 recenseur TEXT,
 controleur TEXT,

 date_recensement DATE,
 date_controle DATE,

 status TEXT

)
LANGUAGE SQL
AS
$$

SELECT

r.id,

CASE WHEN lang='ar' THEN c.nom_ar ELSE c.nom_fr END,
c.annee,

CASE WHEN lang='ar' THEN e.nom_exploitation_ar ELSE e.nom_exploitation_fr END,

CASE
WHEN lang='ar'
THEN ex.prenom_ar || ' ' || ex.nom_ar
ELSE ex.prenom_fr || ' ' || ex.nom_fr
END,

CASE
WHEN lang='ar'
THEN u1.prenom_ar || ' ' || u1.nom_ar
ELSE u1.prenom_fr || ' ' || u1.nom_fr
END,

CASE
WHEN lang='ar'
THEN u2.prenom_ar || ' ' || u2.nom_ar
ELSE u2.prenom_fr || ' ' || u2.nom_fr
END,

r.date_recensement,
r.date_controle,

CASE WHEN lang='ar' THEN s.nom_ar ELSE s.nom_fr END

FROM recensements r

LEFT JOIN recensement_campagne c
ON c.id = r.campagne_id

LEFT JOIN exploitations e
ON e.id = r.exploitation_id

LEFT JOIN exploitants ex
ON ex.id = e.exploitant_id

LEFT JOIN users u1
ON u1.id = r.recenseur_id

LEFT JOIN users u2
ON u2.id = r.controleur_id

LEFT JOIN recensement_status s
ON s.id = r.status_id

ORDER BY r.id;

$$;

SELECT * FROM get_recensements('ar');