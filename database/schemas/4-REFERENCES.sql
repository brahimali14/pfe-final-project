DROP TABLE IF EXISTS niveau_instruction CASCADE;

CREATE TABLE niveau_instruction(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(100) NOT NULL,
 nom_ar VARCHAR(100)
);

INSERT INTO niveau_instruction(nom_fr, nom_ar) VALUES
('Aucun','بدون'),
('Primaire','ابتدائي'),
('Moyen','متوسط'),
('Secondaire','ثانوي'),
('Universitaire','جامعي');

DROP TABLE IF EXISTS formation_agricole CASCADE;

CREATE TABLE formation_agricole(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(100) NOT NULL,
 nom_ar VARCHAR(100)
);

INSERT INTO formation_agricole(nom_fr, nom_ar) VALUES
('Aucun','بدون'),
('Perfectionnement','تكوين تكميلي'),
('Agent technique','تقني'),
('Agent technique spécialisé','تقني متخصص'),
('Technicien','تقني سامي'),
('Technicien supérieur','تقني سامي متخصص'),
('Ingénieur','مهندس'),
('Vétérinaire','طبيب بيطري'),
('Formation PRCHAT','تكوين PRCHAT');

DROP TABLE IF EXISTS statut_juridique CASCADE;

CREATE TABLE statut_juridique(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150)
);

INSERT INTO statut_juridique(nom_fr, nom_ar) VALUES
('Personne physique','شخص طبيعي'),
('Société civile','شركة مدنية'),
('SARL','شركة ذات مسؤولية محدودة'),
('EURL','مؤسسة ذات مسؤولية محدودة'),
('Coopérative','تعاونية'),
('Groupement','تجمع'),
('Location','إيجار'),
('Association','جمعية'),
('Partenariat','شراكة'),
('Sans statut juridique','بدون صفة قانونية'),
('Autre','أخرى');

DROP TABLE IF EXISTS type_accessibilite CASCADE;

CREATE TABLE type_accessibilite(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150)
);

INSERT INTO type_accessibilite(id, nom_fr, nom_ar) VALUES
(1,'Route nationale','طريق وطنية'),
(2,'Chemin de wilaya','طريق ولائية'),
(3,'Route communale','طريق بلدية'),
(4,'Piste rurale','مسلك ريفي'),
(5,'Piste agricole','مسلك فلاحي'),
(6,'Autre','أخرى');

drop table if exists mode_exploitation cascade;

CREATE TABLE mode_exploitation(
 id INT PRIMARY KEY,
 nom_fr VARCHAR(200) NOT NULL,
 nom_ar VARCHAR(200)
);

INSERT INTO mode_exploitation(id, nom_fr, nom_ar) VALUES
(1,'APFA','الاستصلاح في إطار APFA'),
(2,'EAC','مستثمرة فلاحية جماعية'),
(3,'EAI','مستثمرة فلاحية فردية'),
(4,'GCA','مستثمرة فلاحية جماعية'),
(5,'CDARS','التنمية الريفية CDARS'),
(6,'Concession CIM 108, CIM 1839','امتياز فلاحي'),
(7,'Nouvelle concession OTAS','امتياز جديد OTAS'),
(8,'Nouvelle concession ODAS','امتياز جديد ODAS'),
(9,'Exploitation sans titre','استغلال بدون سند'),
(10,'Ferme pilote','مزرعة نموذجية'),
(11,'Etablissement public (EPA, EPIC, EPE)','مؤسسة عمومية'),
(12,'Droit d’usage des forêts','حق استعمال الغابات'),
(13,'Inconnu','غير معروف');

DROP TABLE IF EXISTS statut_terre CASCADE;

CREATE TABLE statut_terre(
 id INT PRIMARY KEY,
 nom_fr VARCHAR(200) NOT NULL,
 nom_ar VARCHAR(200)
);

INSERT INTO statut_terre(id, nom_fr, nom_ar) VALUES
(1,'Melk personnel titré','ملك شخصي موثق'),
(2,'Melk personnel non titré','ملك شخصي غير موثق'),
(3,'Melk en indivision titré','ملك مشترك موثق'),
(4,'Melk en indivision non titré','ملك مشترك غير موثق'),
(5,'Domaine public','الملك العمومي'),
(6,'Domaine privé de l''Etat','ملك خاص للدولة'),
(7,'Wakf privé','وقف خاص'),
(8,'Wakf public','وقف عام'),
(9,'Inconnu','غير معروف');

DROP TABLE IF EXISTS type_superficie CASCADE;

CREATE TABLE type_superficie(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150),
 categorie VARCHAR(50)
);

INSERT INTO type_superficie(nom_fr, nom_ar, categorie) VALUES
('Cultures herbacées','محاصيل عشبية','SAU'),
('Terres en jachère','أراضي بور','SAU'),
('Cultures pérennes','محاصيل دائمة','SAU'),
('Prairies naturelles','مروج طبيعية','SAU'),
('Pacages et parcours','مراعي','SAT'),
('Surfaces improductives','مساحات غير منتجة','SAT'),
('Terres forestières','أراضي الغابات','SAT');

drop table if exists source_energie_type cascade;

CREATE TABLE source_energie_type(
 id INT PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150)
);

INSERT INTO source_energie_type(id, nom_fr, nom_ar) VALUES
(1,'Réseau électrique','الشبكة الكهربائية'),
(2,'Groupe électrogène','مولد كهربائي'),
(3,'Énergie solaire','الطاقة الشمسية'),
(4,'Énergie éolienne','طاقة الرياح'),
(5,'Autres sources','مصادر أخرى');

DROP TABLE IF EXISTS categorie_culture CASCADE;

CREATE TABLE categorie_culture(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150)
);

INSERT INTO categorie_culture(nom_fr, nom_ar) VALUES
('Céréales','الحبوب'),
('Légumineuses sèches','البقول الجافة'),
('Cultures industrielles','المحاصيل الصناعية'),
('Cultures fourragères','المحاصيل العلفية'),
('Cultures maraîchères','الخضر'),
('Cultures condimentaires','التوابل'),
('Plantes aromatiques et médicinales','النباتات العطرية والطبية'),
('Autres cultures','محاصيل أخرى');

DROP TABLE IF EXISTS type_culture CASCADE;

CREATE TABLE type_culture(
 id SERIAL PRIMARY KEY,
 categorie_id INT NOT NULL,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150),

 CONSTRAINT fk_type_culture_categorie
 FOREIGN KEY (categorie_id)
 REFERENCES categorie_culture(id)
);

INSERT INTO type_culture(categorie_id, nom_fr, nom_ar) VALUES
(1,'Blé dur','قمح صلب'),
(1,'Blé tendre','قمح لين'),
(1,'Orge','شعير'),
(1,'Avoine','شوفان'),
(1,'Maïs grain','ذرة'),
(1,'Maïs fourrager','ذرة علفية'),
(1,'Sorgho','ذرة رفيعة'),
(1,'Mil','دخن'),
(1,'Triticale','تريتيكال');

INSERT INTO type_culture(categorie_id, nom_fr, nom_ar) VALUES
(2,'Pois chiche','حمص'),
(2,'Lentilles','عدس'),
(2,'Fève','فول'),
(2,'Féverole','فول علفي'),
(2,'Haricot sec','فاصوليا جافة'),
(2,'Pois sec','بازلاء جافة'),
(2,'Lupin','ترمس');

INSERT INTO type_culture(categorie_id, nom_fr, nom_ar) VALUES
(3,'Tournesol','عباد الشمس'),
(3,'Colza','سلجم زيتي'),
(3,'Soja','صوجا'),
(3,'Betterave sucrière','شمندر سكري'),
(3,'Tabac','تبغ'),
(3,'Coton','قطن'),
(3,'Tomate industrielle','طماطم صناعية');

INSERT INTO type_culture(categorie_id, nom_fr, nom_ar) VALUES
(4,'Luzerne','فصة'),
(4,'Sulla','سولا'),
(4,'Trèfle','برسيم'),
(4,'Ray grass','راي غراس'),
(4,'Orge fourragère','شعير علفي'),
(4,'Avoine fourragère','شوفان علفي'),
(4,'Maïs ensilage','ذرة سيلاج');

INSERT INTO type_culture(categorie_id, nom_fr, nom_ar) VALUES
(5,'Pomme de terre','بطاطا'),
(5,'Oignon','بصل'),
(5,'Ail','ثوم'),
(5,'Tomate','طماطم'),
(5,'Poivron','فلفل'),
(5,'Piment','فلفل حار'),
(5,'Aubergine','باذنجان'),
(5,'Courgette','كوسة'),
(5,'Concombre','خيار'),
(5,'Carotte','جزر'),
(5,'Navet','لفت'),
(5,'Betterave','شمندر'),
(5,'Chou','كرنب'),
(5,'Chou fleur','قرنبيط'),
(5,'Laitue','خس'),
(5,'Haricot vert','فاصوليا خضراء'),
(5,'Pastèque','بطيخ'),
(5,'Melon','شمام');

INSERT INTO type_culture(categorie_id, nom_fr, nom_ar) VALUES
(6,'Coriandre','قزبر'),
(6,'Persil','معدنوس'),
(6,'Cumin','كمون'),
(6,'Fenouil','شمر'),
(6,'Anis','يانسون');

INSERT INTO type_culture(categorie_id, nom_fr, nom_ar) VALUES
(7,'Romarin','إكليل الجبل'),
(7,'Thym','زعتر'),
(7,'Lavande','خزامى'),
(7,'Menthe','نعناع'),
(7,'Verveine','لويزة');

INSERT INTO type_culture(categorie_id, nom_fr, nom_ar) VALUES
(8,'Autres cultures','محاصيل أخرى');

DROP TABLE IF EXISTS type_arbre CASCADE;

CREATE TABLE type_arbre(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150)
);

INSERT INTO type_arbre(nom_fr, nom_ar) VALUES
('Olivier','زيتون'),
('Figuier','تين'),
('Agrumes','حمضيات'),
('Pommier','تفاح'),
('Amandier','لوز'),
('Palmier dattier','نخيل'),
('Grenadier','رمان'),
('Caroubier','خروب'),
('Autres arbres','أشجار أخرى');

DROP TABLE IF EXISTS type_animal CASCADE;

CREATE TABLE type_animal(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150)
);

INSERT INTO type_animal(nom_fr, nom_ar) VALUES
('Bovins','أبقار'),
('Ovins','أغنام'),
('Caprins','ماعز'),
('Camelins','إبل'),
('Equins','خيول'),
('Mulets','بغال'),
('Asins','حمير'),
('Cuniculture','أرانب');

DROP TABLE IF EXISTS categorie_bovin CASCADE;

CREATE TABLE categorie_bovin(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150)
);

INSERT INTO categorie_bovin(nom_fr, nom_ar) VALUES
('Vaches laitières BLM','أبقار الحلوب المتطورة'),
('Vaches laitières BLA','أبقار الحلوب المحسنة'),
('Vaches laitières BLL','أبقار الحلوب الحلية');

DROP TABLE IF EXISTS type_aviculture CASCADE;

CREATE TABLE type_aviculture(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150)
);

INSERT INTO type_aviculture(nom_fr, nom_ar) VALUES
('Poules','دجاج'),
('Dindes','ديك رومي'),
('Autre aviculture','دواجن أخرى');

DROP TABLE IF EXISTS type_ruche CASCADE;

CREATE TABLE type_ruche(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150)
);

INSERT INTO type_ruche(nom_fr, nom_ar) VALUES
('Ruches modernes','خلايا عصرية'),
('Ruches traditionnelles','خلايا تقليدية');

DROP TABLE IF EXISTS categorie_batiment CASCADE;

CREATE TABLE categorie_batiment(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150)
);

INSERT INTO categorie_batiment(nom_fr, nom_ar) VALUES
('Habitation','سكن'),
('Élevage','تربية المواشي'),
('Production','إنتاج'),
('Stockage','تخزين'),
('Transformation','تحويل'),
('Collecte','جمع');

DROP TABLE IF EXISTS type_batiment CASCADE;

CREATE TABLE type_batiment(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150),
 categorie_id INT,

 CONSTRAINT fk_type_batiment_categorie
 FOREIGN KEY (categorie_id)
 REFERENCES categorie_batiment(id)
);

INSERT INTO type_batiment(nom_fr, nom_ar, categorie_id) VALUES
('Bâtiment d’habitation','سكن',1),
('Bergerie','إسطبل الأغنام',2),
('Étable','إسطبل الأبقار',2),
('Poulailler','بيت الدواجن',2),
('Serre tunnel','بيت بلاستيكي نفق',3),
('Serre multi chapelle','بيت بلاستيكي متعدد',3),
('Bâtiment de stockage','مخزن',4),
('Chambre froide','غرفة تبريد',4),
('Unité de transformation','وحدة تحويل',5),
('Centre de collecte de lait','مركز جمع الحليب',6);

DROP TABLE IF EXISTS type_materiel CASCADE;

CREATE TABLE type_materiel(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150)
);

INSERT INTO type_materiel(nom_fr, nom_ar) VALUES
('Tracteur','جرار'),
('Moissonneuse batteuse','حصادة'),
('Motoculteur','آلة حرث صغيرة'),
('Charrue','محراث'),
('Cover crop','آلة تسوية'),
('Epandeur d’engrais','آلة نثر السماد'),
('Pulvérisateur','آلة رش'),
('Semoir','آلة بذر'),
('Arracheuse pomme de terre','آلة قلع البطاطا'),
('Motopompe','مضخة');

DROP TABLE IF EXISTS type_ouvrage_eau CASCADE;

CREATE TABLE type_ouvrage_eau(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150),
 categorie VARCHAR(50)
);

INSERT INTO type_ouvrage_eau(nom_fr, nom_ar, categorie) VALUES
('Barrage','سد','GPI'),
('Station de pompage','محطة ضخ','GPI'),
('Forage','بئر ارتوازي','PMH'),
('Puits','بئر','PMH'),
('Foggara','فقارة','PMH'),
('Source','عين ماء','PMH'),
('Petit barrage','سد صغير','PMH'),
('Retenue collinaire','بحيرة جبلية','PMH');

DROP TABLE IF EXISTS mode_irrigation CASCADE;

CREATE TABLE mode_irrigation(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150)
);

INSERT INTO mode_irrigation(nom_fr, nom_ar) VALUES
('Aspersion classique','رش'),
('Gravitaire','ري سطحي'),
('Epandage de crues','ري بالفيض'),
('Goutte à goutte','ري بالتنقيط'),
('Pivot','محور'),
('Enrouleur','مدفع ري'),
('Pluie artificielle','أمطار اصطناعية'),
('Foggara','فقارة'),
('Autre','أخرى');

DROP TABLE IF EXISTS mode_stockage_eau CASCADE;

CREATE TABLE mode_stockage_eau(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150)
);

INSERT INTO mode_stockage_eau(nom_fr, nom_ar) VALUES
('Bassin de stockage','حوض تخزين'),
('Réservoir / citerne','خزان'),
('Château d''eau','خزان مرتفع'),
('Retenue collinaire','بحيرة جبلية'),
('Barrage','سد'),
('Autre mode de stockage','طريقة تخزين أخرى');

DROP TABLE IF EXISTS type_travail CASCADE;

CREATE TABLE type_travail(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(150) NOT NULL,
 nom_ar VARCHAR(150),
 categorie VARCHAR(50)
);

INSERT INTO type_travail(nom_fr, nom_ar, categorie) VALUES
('Co-exploitants','مستثمرون مشاركون','familial'),
('Ouvriers permanents','عمال دائمون','salarié'),
('Ouvriers saisonniers','عمال موسميون','salarié'),
('Main d’œuvre familiale','عمل عائلي','familial');

drop table if exists type_temps_travail cascade;

CREATE TABLE type_temps_travail(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(50),
 nom_ar VARCHAR(50)
);

INSERT INTO type_temps_travail(nom_fr,nom_ar) VALUES
('Permanent','دائم'),
('Saisonnier','موسمي'),
('Occasionnel','عرضي');

drop table if exists sexe cascade;

CREATE TABLE sexe(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(20),
 nom_ar VARCHAR(20)
);

INSERT INTO sexe(nom_fr, nom_ar) VALUES
('Masculin','ذكر'),
('Féminin','أنثى');

drop table if exists type_assurance cascade;

CREATE TABLE type_assurance(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(50),
 nom_ar VARCHAR(50)
);

INSERT INTO type_assurance(nom_fr, nom_ar) VALUES
('CASNOS','كاسنوس'),
('CNAS','كنـاس');

drop table if exists nature_exploitant cascade;

CREATE TABLE nature_exploitant(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(50),
 nom_ar VARCHAR(50)
);

INSERT INTO nature_exploitant(nom_fr, nom_ar) VALUES
('Propriétaire','مالك'),
('Locataire','مستأجر'),
('Autre','أخرى');

DROP TABLE IF EXISTS type_activite CASCADE;

CREATE TABLE type_activite(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(100),
 nom_ar VARCHAR(100)
);

INSERT INTO type_activite(nom_fr,nom_ar) VALUES
('Production végétale','إنتاج نباتي'),
('Production animale','إنتاج حيواني'),
('Mixte','نشاط مختلط');

DROP TABLE IF EXISTS type_activite_exploitant CASCADE;

CREATE TABLE type_telephone(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(50),
 nom_ar VARCHAR(50)
);

INSERT INTO type_telephone(nom_fr,nom_ar) VALUES
('Fixe','هاتف ثابت'),
('Mobile','هاتف نقال');

DROP TABLE IF EXISTS recensement_status cascade;

CREATE TABLE recensement_status(
 id SERIAL PRIMARY KEY,
 nom_fr VARCHAR(50),
 nom_ar VARCHAR(50)
);

insert into recensement_status(nom_fr, nom_ar) values
('En cours','قيد الإنجاز'),
('Recensé','تم الإحصاء'),
('Contrôlé','تم المراقبة'),
('Validé','تم الاعتماد'),
('Rejeté','مرفوض');