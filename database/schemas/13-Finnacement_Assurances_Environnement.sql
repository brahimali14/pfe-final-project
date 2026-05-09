DROP TABLE IF EXISTS type_financement CASCADE;
DROP TABLE IF EXISTS financements CASCADE;
DROP TABLE IF EXISTS type_credit_bancaire CASCADE;
DROP TABLE IF EXISTS credit_bancaire CASCADE;
DROP TABLE IF EXISTS type_soutien_public CASCADE;
DROP TABLE IF EXISTS soutien_public CASCADE;
DROP TABLE IF EXISTS type_assurance_agricole CASCADE;
DROP TABLE IF EXISTS assurances_agricoles CASCADE;
DROP TABLE IF EXISTS type_etablissement_proximite CASCADE;
DROP TABLE IF EXISTS etablissements_proximite CASCADE;
DROP TABLE IF EXISTS type_ecoulement CASCADE;
DROP TABLE IF EXISTS ecoulements_produits CASCADE;
DROP TABLE IF EXISTS type_marche CASCADE;
DROP TABLE IF EXISTS marches_produits CASCADE;
DROP TABLE IF EXISTS type_organisation_agricole CASCADE;
DROP TABLE IF EXISTS organisations_agricoles CASCADE;

CREATE TABLE type_financement(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150),
 nom_ar VARCHAR(150)
);

INSERT INTO type_financement (nom_fr, nom_ar) VALUES
('Ressources propres','موارد ذاتية'),
('Crédit bancaire','قرض بنكي'),
('Soutien public','دعم عمومي'),
('Emprunt à un tiers','قرض من الغير');

CREATE TABLE financements(
 recensement_id INT,
 type_financement_id INT,

 PRIMARY KEY(recensement_id,type_financement_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_financement_id)
 REFERENCES type_financement(id)
);

INSERT INTO financements VALUES
(1,1),
(1,2);

CREATE TABLE type_credit_bancaire(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150),
 nom_ar VARCHAR(150)
);

INSERT INTO type_credit_bancaire (nom_fr, nom_ar) VALUES
('Ettahadi','الاتحادي'),
('Classique','كلاسيكي'),
('Leasing','إيجار تمويلي'),
('Rfig','رفيق');

CREATE TABLE credit_bancaire(
 recensement_id INT,
 type_credit_id INT,

 PRIMARY KEY(recensement_id,type_credit_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_credit_id)
 REFERENCES type_credit_bancaire(id)
);

INSERT INTO credit_bancaire VALUES
(1,1),
(1,4);

CREATE TABLE type_soutien_public(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150),
 nom_ar VARCHAR(150)
);

INSERT INTO type_soutien_public (nom_fr, nom_ar) VALUES
('Financier','مالي'),
('Matériel','عتاد'),
('Cultures','محاصيل');

CREATE TABLE soutien_public(
 recensement_id INT,
 type_soutien_id INT,

 PRIMARY KEY(recensement_id,type_soutien_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_soutien_id)
 REFERENCES type_soutien_public(id)
);

INSERT INTO soutien_public VALUES
(1,1),
(1,2);

CREATE TABLE type_assurance_agricole(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150),
 nom_ar VARCHAR(150)
);

INSERT INTO type_assurance_agricole (nom_fr, nom_ar) VALUES
('Terre','الأرض'),
('Personnel','العمال'),
('Cultures','المحاصيل'),
('Bâtiments','المباني'),
('Matériels','العتاد'),
('Cheptel','المواشي');

CREATE TABLE assurances_agricoles(
 recensement_id INT,
 type_assurance_id INT,

 PRIMARY KEY(recensement_id,type_assurance_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_assurance_id)
 REFERENCES type_assurance_agricole(id)
);

INSERT INTO assurances_agricoles VALUES
(1,3),
(1,6);

CREATE TABLE type_etablissement_proximite(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150),
 nom_ar VARCHAR(150)
);

INSERT INTO type_etablissement_proximite (nom_fr, nom_ar) VALUES
('Banque','بنك'),
('Poste','البريد'),
('Assurances','التأمينات'),
('Fournisseur','مورد'),
('Vétérinaire','طبيب بيطري'),
('Laboratoire','مخبر'),
('BET','مكتب دراسات'),
('Coopératives spécialisées','تعاونيات متخصصة');

CREATE TABLE etablissements_proximite(
 recensement_id INT,
 type_etablissement_id INT,

 PRIMARY KEY(recensement_id,type_etablissement_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_etablissement_id)
 REFERENCES type_etablissement_proximite(id)
);

INSERT INTO etablissements_proximite VALUES
(1,1),
(1,2),
(1,5);

CREATE TABLE type_ecoulement(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150),
 nom_ar VARCHAR(150)
);

INSERT INTO type_ecoulement (nom_fr, nom_ar) VALUES
('Vente sur pied','بيع على الحقل'),
('Au marché de gros','سوق الجملة'),
('Intermédiaire','وسيط'),
('Vente directe','بيع مباشر');

CREATE TABLE ecoulements_produits(
 recensement_id INT,
 type_ecoulement_id INT,

 PRIMARY KEY(recensement_id,type_ecoulement_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_ecoulement_id)
 REFERENCES type_ecoulement(id)
);

INSERT INTO ecoulements_produits VALUES
(1,2),
(1,4);

CREATE TABLE type_marche(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150),
 nom_ar VARCHAR(150)
);

INSERT INTO type_marche (nom_fr, nom_ar) VALUES
('Local','محلي'),
('National','وطني'),
('International','دولي');

CREATE TABLE marches_produits(
 recensement_id INT,
 type_marche_id INT,

 PRIMARY KEY(recensement_id,type_marche_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_marche_id)
 REFERENCES type_marche(id)
);

INSERT INTO marches_produits VALUES
(1,1),
(1,2);

CREATE TABLE type_organisation_agricole(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150),
 nom_ar VARCHAR(150)
);

INSERT INTO type_organisation_agricole (nom_fr, nom_ar) VALUES
('Coopérative agricole','تعاونية فلاحية'),
('Association professionnelle agricole','جمعية مهنية فلاحية'),
('Groupe intérêt commun (GIC)','مجموعة المصالح المشتركة'),
('Conseil de wilaya interprofessionnel des filières agricoles (CWIFA)','المجلس الولائي المهني'),
('Autres associations','جمعيات أخرى');

CREATE TABLE organisations_agricoles(
 recensement_id INT,
 type_organisation_id INT,

 PRIMARY KEY(recensement_id,type_organisation_id),

 FOREIGN KEY(recensement_id)
 REFERENCES recensements(id),

 FOREIGN KEY(type_organisation_id)
 REFERENCES type_organisation_agricole(id)
);

INSERT INTO organisations_agricoles VALUES
(1,1),
(1,3);