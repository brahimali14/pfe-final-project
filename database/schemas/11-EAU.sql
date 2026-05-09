DROP TABLE IF EXISTS ouvrages_eau CASCADE;

CREATE TABLE ouvrages_eau(
 recensement_id INT,
 type_ouvrage_id INT,
 nombre INT,
 PRIMARY KEY(recensement_id, type_ouvrage_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_ouvrage_id)
 REFERENCES type_ouvrage_eau(id)
);

DROP TABLE IF EXISTS irrigation CASCADE;

CREATE TABLE irrigation(
 recensement_id INT,
 mode_irrigation_id INT,
 surface DECIMAL(12,2),

 PRIMARY KEY(recensement_id, mode_irrigation_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(mode_irrigation_id)
 REFERENCES mode_irrigation(id)
);

DROP TABLE IF EXISTS intrants CASCADE;

CREATE TABLE intrants(
 recensement_id INT PRIMARY KEY,
 semences_selectionnees BOOLEAN,
 semences_certifiees BOOLEAN,
 bio BOOLEAN,
 semences_ferme BOOLEAN,
 engrais_azotes BOOLEAN,
 engrais_phosphates BOOLEAN,
 engrais_mineraux BOOLEAN,
 fumier_organique BOOLEAN,
 produits_phytosanitaires BOOLEAN,

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id)
);

INSERT INTO ouvrages_eau VALUES
(1,1,1),   -- barrage
(1,3,2),   -- forage
(1,4,1);   -- puits

INSERT INTO irrigation VALUES
(1,1,20),   -- aspersion
(1,4,15),   -- goutte à goutte
(1,5,10);   -- pivot

INSERT INTO intrants VALUES
(
    1,
    TRUE,
    FALSE,
    FALSE,
    TRUE,
    TRUE,
    TRUE,
    FALSE,
    TRUE,
    TRUE
);