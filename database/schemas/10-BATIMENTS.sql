DROP TABLE IF EXISTS batiments CASCADE;

CREATE TABLE batiments(
 recensement_id INT,
 type_batiment_id INT,
 nombre INT,
 surface DECIMAL(12,2),

 PRIMARY KEY(recensement_id, type_batiment_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_batiment_id)
 REFERENCES type_batiment(id)
);

DROP TABLE IF EXISTS materiels CASCADE;

CREATE TABLE materiels(
 recensement_id INT,
 type_materiel_id INT,
 nombre INT,

 PRIMARY KEY(recensement_id, type_materiel_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_materiel_id)
 REFERENCES type_materiel(id)
);

DROP TABLE IF EXISTS main_oeuvre CASCADE;

CREATE TABLE main_oeuvre(
 recensement_id INT,
 type_travail_id INT,
 sexe_id INT,
 type_temps_id INT,
 nb INT,

 PRIMARY KEY(recensement_id,type_travail_id,sexe_id,type_temps_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_travail_id)
 REFERENCES type_travail(id),

 FOREIGN KEY(sexe_id)
 REFERENCES sexe(id),

 FOREIGN KEY(type_temps_id)
 REFERENCES type_temps_travail(id)
);

DROP TABLE IF EXISTS menage_agricole CASCADE;

CREATE TABLE menage_agricole(
 recensement_id INT PRIMARY KEY,
 nb_personnes INT,
 nb_adultes INT,
 nb_enfants INT,

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id)
);

INSERT INTO batiments(
 recensement_id,
 type_batiment_id,
 nombre,
 surface
)
VALUES
(1,1,1,120),   -- habitation
(1,2,2,300),   -- bergerie
(1,3,1,250),   -- étable
(1,5,3,450),   -- serre tunnel
(1,7,1,180);   -- bâtiment stockage

INSERT INTO materiels(
 recensement_id,
 type_materiel_id,
 nombre
)
VALUES
(1,1,2),   -- tracteurs
(1,2,1),   -- moissonneuse
(1,3,3),   -- motoculteur
(1,6,2),   -- épandeur engrais
(1,10,4);  -- motopompe

INSERT INTO main_oeuvre(
 recensement_id,
 type_travail_id,
 sexe_id,
 type_temps_id,
 nb
)
VALUES
(1,1,1,1,1),   -- exploitant homme
(1,4,2,1,1),   -- aide familiale femme
(1,2,1,1,2),   -- ouvriers permanents hommes
(1,3,1,2,5),   -- ouvriers saisonniers hommes
(1,3,2,2,3);   -- ouvriers saisonniers femmes

INSERT INTO menage_agricole(
 recensement_id,
 nb_personnes,
 nb_adultes,
 nb_enfants
)
VALUES
(1,6,4,2);