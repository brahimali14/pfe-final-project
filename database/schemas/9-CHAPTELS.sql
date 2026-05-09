DROP TABLE IF EXISTS cheptel CASCADE;

CREATE TABLE cheptel(
 recensement_id INT,
 animal_type_id INT,
 nombre_total INT,
 nb_femelle INT,

 PRIMARY KEY(recensement_id, animal_type_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(animal_type_id)
 REFERENCES type_animal(id)
);

DROP TABLE IF EXISTS bovins CASCADE;

CREATE TABLE bovins(
 recensement_id INT,
 categorie_bovin_id INT,
 nombre INT,

 PRIMARY KEY(recensement_id, categorie_bovin_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(categorie_bovin_id)
 REFERENCES categorie_bovin(id)
);

DROP TABLE IF EXISTS aviculture CASCADE;

CREATE TABLE aviculture(
 recensement_id INT,
 type_aviculture_id INT,
 nb_ponte INT,
 nb_chaire INT,

 PRIMARY KEY(recensement_id, type_aviculture_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_aviculture_id)
 REFERENCES type_aviculture(id)
);

DROP TABLE IF EXISTS apiculture CASCADE;

CREATE TABLE apiculture(
 recensement_id INT,
 type_ruche_id INT,
 nb_ruches_total INT,
 nb_ruches_pleine INT,

 PRIMARY KEY(recensement_id, type_ruche_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_ruche_id)
 REFERENCES type_ruche(id)
);

INSERT INTO cheptel(
 recensement_id,
 animal_type_id,
 nombre_total,
 nb_femelle
)
VALUES
(1,2,120,80),   -- Ovins
(1,3,45,30),    -- Caprins
(1,4,12,8),     -- Camelins
(1,5,6,4),      -- Equins
(1,8,20,12);    -- Cuniculture

INSERT INTO bovins(
 recensement_id,
 categorie_bovin_id,
 nombre
)
VALUES
(1,1,15),  -- BLM
(1,2,10),  -- BLA
(1,3,8);   -- BLL

INSERT INTO aviculture(
 recensement_id,
 type_aviculture_id,
 nb_ponte,
 nb_chaire
)
VALUES
(1,1,200,50),   -- Poules
(1,2,20,10),    -- Dindes
(1,3,30,15);    -- Autres volailles

INSERT INTO apiculture(
 recensement_id,
 type_ruche_id,
 nb_ruches_total,
 nb_ruches_pleine
)
VALUES
(1,1,40,30),   -- Ruches modernes
(1,2,15,8);    -- Ruches traditionnelles

