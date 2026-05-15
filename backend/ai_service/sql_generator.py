import re
import logging
import os
from typing import Optional, Tuple
import requests

logger = logging.getLogger(__name__)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:7b-instruct")
PRIMARY_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:7b-instruct")
FALLBACK_MODEL = os.getenv("OLLAMA_FALLBACK", "sqlcoder:7b")
USE_LLM = os.getenv("USE_LLM", "1")

QUERY_TEMPLATES = {
    "count_wilayas": "SELECT COUNT(*) AS total FROM wilayas;",
    "list_wilayas": "SELECT nom_fr FROM wilayas LIMIT 100;",
    "count_communes": "SELECT COUNT(*) AS total FROM communes;",
    "list_communes": "SELECT nom_fr FROM communes LIMIT 100;",
    "count_exploitations": "SELECT COUNT(*) AS total FROM exploitations;",
    "count_exploitants": "SELECT COUNT(*) AS total FROM exploitants;",
    "count_recensements": "SELECT COUNT(*) AS total FROM recensements;",
    "count_recensement_campagne": "SELECT COUNT(*) AS total FROM recensement_campagne;",
    "list_recensement_campagne": "SELECT nom_fr, annee FROM recensement_campagne ORDER BY annee DESC LIMIT 100;",
    
    "exploitations_electricity": "SELECT COUNT(*) FROM exploitations WHERE acces_reseau_electrique = TRUE;",
    "exploitations_internet": "SELECT COUNT(*) FROM exploitations WHERE acces_internet = TRUE;",
    "cultures_wheat": "SELECT tc.nom_fr AS culture_type, tc.nom_ar AS culture_ar, c.surface_sec, c.surface_irrigue FROM cultures c JOIN type_culture tc ON c.type_culture_id = tc.id WHERE tc.nom_fr ILIKE '%blé%' OR tc.nom_ar LIKE '%قمح%';",
    "cultures_all": "SELECT tc.nom_fr AS culture_type, tc.nom_ar AS culture_ar, SUM(c.surface_sec) AS total_sec, SUM(c.surface_irrigue) AS total_irrigue FROM cultures c JOIN type_culture tc ON c.type_culture_id = tc.id GROUP BY tc.nom_fr, tc.nom_ar ORDER BY total_sec DESC;",
    
    "exploitants_casnos": "SELECT COUNT(*) FROM exploitants e JOIN type_assurance t ON e.type_assurance_id = t.id WHERE t.nom_fr ILIKE '%CASNOS%';",
    "exploitants_male": "SELECT COUNT(*) FROM exploitants e JOIN sexe s ON e.sexe_id = s.id WHERE s.nom_fr ILIKE '%masculin%';",
    "exploitants_female": "SELECT COUNT(*) FROM exploitants e JOIN sexe s ON e.sexe_id = s.id WHERE s.nom_fr ILIKE '%feminin%';",
    "exploitants_university": "SELECT COUNT(*) FROM exploitants e JOIN niveau_instruction n ON e.niveau_instruction_id = n.id WHERE n.nom_fr ILIKE '%universitaire%';",
    "exploitants_agricultural_family": "SELECT COUNT(*) FROM exploitants WHERE issu_famille_agricole = TRUE;",
    "exploitants_agricultural_training": "SELECT COUNT(*) FROM exploitants e JOIN formation_agricole f ON e.formation_agricole_id = f.id WHERE f.nom_fr IS NOT NULL AND f.nom_fr != '';",
    "exploitants_social_benefits": "SELECT COUNT(*) FROM exploitants WHERE beneficie_dispositif_social = TRUE;",
    "exploitants_registered_chamber": "SELECT COUNT(*) FROM exploitants WHERE inscrit_chambre_agri = TRUE;",
    
    "exploitations_solar_energy": "SELECT COUNT(*) FROM exploitations ex JOIN sources_energie se ON se.exploitation_id = ex.id JOIN source_energie_type set ON se.type_source_id = set.id WHERE set.nom_fr ILIKE '%solaire%';",
    
    "exploitations_by_wilaya": "SELECT w.nom_fr AS wilaya, COUNT(ex.id) AS nb_exploitations FROM wilayas w JOIN communes c ON c.wilaya_id = w.id JOIN exploitations ex ON ex.commune_id = c.id GROUP BY w.nom_fr ORDER BY nb_exploitations DESC LIMIT 50;",
    
    "livestock_by_type": "SELECT ta.nom_fr, COALESCE(SUM(c.nombre_total), 0) FROM cheptel c JOIN type_animal ta ON c.animal_type_id = ta.id GROUP BY ta.nom_fr;",
    "livestock_by_commune": "SELECT c.nom_fr AS commune, COALESCE(SUM(ch.nombre_total), 0) AS total_livestock FROM communes c LEFT JOIN exploitations ex ON ex.commune_id = c.id LEFT JOIN recensements r ON r.exploitation_id = ex.id LEFT JOIN cheptel ch ON ch.recensement_id = r.id GROUP BY c.nom_fr ORDER BY total_livestock DESC LIMIT 50;",
    "livestock_by_wilaya": "SELECT w.nom_fr AS wilaya, ta.nom_fr AS animal_type, COALESCE(SUM(ch.nombre_total), 0) AS total FROM wilayas w LEFT JOIN communes c ON c.wilaya_id = w.id LEFT JOIN exploitations ex ON ex.commune_id = c.id LEFT JOIN recensements r ON r.exploitation_id = ex.id LEFT JOIN cheptel ch ON ch.recensement_id = r.id LEFT JOIN type_animal ta ON ch.animal_type_id = ta.id GROUP BY w.nom_fr, ta.nom_fr ORDER BY w.nom_fr, total DESC LIMIT 200;",
    "mechanization_by_wilaya": "SELECT w.nom_fr AS wilaya, COUNT(DISTINCT CASE WHEN tm.nom_fr ILIKE '%tracteur%' THEN ex.id END) AS nb_tractors, COUNT(DISTINCT ex.id) AS total_farms, ROUND(COUNT(DISTINCT CASE WHEN tm.nom_fr ILIKE '%tracteur%' THEN ex.id END) * 100.0 / NULLIF(COUNT(DISTINCT ex.id), 0), 2) AS mechanization_index FROM wilayas w JOIN communes c ON c.wilaya_id = w.id JOIN exploitations ex ON ex.commune_id = c.id LEFT JOIN recensements r ON r.exploitation_id = ex.id LEFT JOIN materiels m ON m.recensement_id = r.id LEFT JOIN type_materiel tm ON m.type_materiel_id = tm.id GROUP BY w.nom_fr ORDER BY mechanization_index DESC LIMIT 58;",
    "cattle_total": "SELECT COALESCE(SUM(c.nombre_total), 0) FROM cheptel c JOIN type_animal ta ON c.animal_type_id = ta.id WHERE ta.nom_fr = 'Bovins';",
    "sheep_goats_total": "SELECT SUM(c.nombre_total) FROM cheptel c JOIN type_animal ta ON c.animal_type_id = ta.id WHERE ta.nom_fr ILIKE '%ovin%' OR ta.nom_fr ILIKE '%caprin%';",
    "olive_trees": "SELECT SUM(a.nombre) FROM arbres a JOIN type_arbre ta ON a.type_arbre_id = ta.id WHERE ta.nom_fr ILIKE '%olivier%';",
    "date_palms": "SELECT SUM(a.nombre) FROM arbres a JOIN type_arbre ta ON a.type_arbre_id = ta.id WHERE ta.nom_fr ILIKE '%palmier%' OR ta.nom_fr ILIKE '%dattier%';",
    "citrus_trees": "SELECT SUM(a.nombre) FROM arbres a JOIN type_arbre ta ON a.type_arbre_id = ta.id WHERE ta.nom_fr ILIKE '%agrume%';",
    "total_superficie": "SELECT SUM(superficie_non_batie) AS total_superficie FROM exploitations;",
    "farms_by_legal_status": "SELECT sj.nom_fr AS statut, COUNT(ex.id) AS nb FROM exploitations ex JOIN statut_juridique sj ON ex.statut_juridique_id = sj.id GROUP BY sj.nom_fr ORDER BY nb DESC;",
    "farms_by_activity": "SELECT ta.nom_fr AS activite, COUNT(ex.id) AS nb FROM exploitations ex JOIN type_activite ta ON ex.activite_exploitation_id = ta.id GROUP BY ta.nom_fr ORDER BY nb DESC;",
    "beehives": "SELECT SUM(ap.nb_ruches_total) AS total_ruches FROM apiculture ap;",
    "farms_with_tractors": "SELECT COUNT(DISTINCT ex.id) FROM exploitations ex JOIN materiels m ON m.recensement_id IN (SELECT id FROM recensements WHERE exploitation_id = ex.id) JOIN type_materiel tm ON m.type_materiel_id = tm.id WHERE tm.nom_fr ILIKE '%tracteur%';",
    "farms_fertilizers": "SELECT COUNT(DISTINCT ex.id) FROM exploitations ex JOIN intrants i ON i.recensement_id IN (SELECT id FROM recensements WHERE exploitation_id = ex.id) WHERE i.engrais_azotes = TRUE OR i.engrais_phosphates = TRUE OR i.engrais_mineraux = TRUE;",
    "farms_irrigation": "SELECT COUNT(DISTINCT ex.id) FROM exploitations ex JOIN irrigation i ON i.recensement_id IN (SELECT id FROM recensements WHERE exploitation_id = ex.id);",
    "total_irrigated_surface": "SELECT SUM(i.surface) FROM irrigation i;",
    
    "exploitations_in_wilaya": lambda name: f"SELECT COUNT(*) FROM exploitations ex JOIN communes c ON ex.commune_id = c.id JOIN wilayas w ON c.wilaya_id = w.id WHERE w.nom_fr ILIKE '%{name}%' OR w.nom_ar LIKE '%{name}%';",
    "exploitants_in_wilaya": lambda name: f"SELECT COUNT(*) FROM exploitants exp JOIN exploitations ex ON exp.id = ex.exploitant_id JOIN communes c ON ex.commune_id = c.id JOIN wilayas w ON c.wilaya_id = w.id WHERE w.nom_fr ILIKE '%{name}%' OR w.nom_ar LIKE '%{name}%';",
    
    "exploitants_by_education": "SELECT n.nom_fr AS education_level, COUNT(e.id) AS total FROM exploitants e JOIN niveau_instruction n ON e.niveau_instruction_id = n.id GROUP BY n.nom_fr ORDER BY total DESC;",
    
    "wilayas_with_communes": "SELECT w.nom_fr AS wilaya, COUNT(c.id) AS nb_communes FROM wilayas w LEFT JOIN communes c ON c.wilaya_id = w.id GROUP BY w.nom_fr ORDER BY nb_communes DESC;",
    
    "wilaya_most_exploitations": "SELECT w.nom_fr AS wilaya, COUNT(ex.id) AS nb_exploitations FROM wilayas w JOIN communes c ON c.wilaya_id = w.id JOIN exploitations ex ON ex.commune_id = c.id GROUP BY w.nom_fr ORDER BY nb_exploitations DESC LIMIT 1;",

    "running_total_by_year": "SELECT rc.annee AS year, COUNT(ex.id) AS count, SUM(COUNT(ex.id)) OVER (ORDER BY rc.annee) AS running_total FROM recensement_campagne rc JOIN recensements r ON rc.id = r.campagne_id JOIN exploitations ex ON r.exploitation_id = ex.id GROUP BY rc.annee ORDER BY rc.annee;",
    "growth_rate_yoy": "WITH yearly AS (SELECT rc.annee AS year, COUNT(ex.id) AS count FROM recensement_campagne rc JOIN recensements r ON rc.id = r.campagne_id JOIN exploitations ex ON r.exploitation_id = ex.id GROUP BY rc.annee) SELECT year, count, LAG(count) OVER (ORDER BY year) AS prev_year, ROUND((count - LAG(count) OVER (ORDER BY year)) * 100.0 / NULLIF(LAG(count) OVER (ORDER BY year), 0), 2) AS growth_rate FROM yearly ORDER BY year;",
    "stddev_farm_sizes": "SELECT STDDEV_POP(superficie_non_batie) AS stddev_size, VARIANCE(superficie_non_batie) AS variance_size FROM exploitations;",
    "ranking_wilaya_farms": "SELECT w.nom_fr AS wilaya, COUNT(ex.id) AS nb, ROW_NUMBER() OVER (ORDER BY COUNT(ex.id) DESC) AS rank FROM wilayas w JOIN communes c ON c.wilaya_id = w.id JOIN exploitations ex ON ex.commune_id = c.id GROUP BY w.nom_fr;",

    "avg_farm_size": "SELECT AVG(superficie_non_batie) AS avg_size FROM exploitations;",
    "median_farm_size": "SELECT PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY superficie_non_batie) AS median_size FROM exploitations;",
    "min_farm_size": "SELECT MIN(superficie_non_batie) AS min_size FROM exploitations;",
    "max_farm_size": "SELECT MAX(superficie_non_batie) AS max_size FROM exploitations;",
    "farm_size_distribution": "SELECT superficie_non_batie AS size_range, COUNT(*) AS count FROM exploitations GROUP BY superficie_non_batie ORDER BY superficie_non_batie;",
    "variance_farm_sizes": "SELECT VARIANCE(superficie_non_batie) AS variance_size FROM exploitations;",
    "statistical_summary": "SELECT AVG(superficie_non_batie) AS avg, MIN(superficie_non_batie) AS min, MAX(superficie_non_batie) AS max, STDDEV_POP(superficie_non_batie) AS stddev, VARIANCE(superficie_non_batie) AS variance FROM exploitations;",

    "percentage_electricity": "SELECT COUNT(CASE WHEN acces_reseau_electrique = TRUE THEN 1 END) * 100.0 / NULLIF(COUNT(*), 0) AS percentage FROM exploitations;",
    "percentage_male": "SELECT COUNT(CASE WHEN s.nom_fr ILIKE '%masculin%' THEN 1 END) * 100.0 / COUNT(*) AS percentage FROM exploitants e JOIN sexe s ON e.sexe_id = s.id;",
    "percentage_irrigation": "SELECT COUNT(DISTINCT ex.id) * 100.0 / (SELECT COUNT(*) FROM exploitations) AS percentage FROM exploitations ex JOIN irrigation i ON i.recensement_id IN (SELECT id FROM recensements WHERE exploitation_id = ex.id);",
    "percentage_internet": "SELECT COUNT(CASE WHEN acces_internet = TRUE THEN 1 END) * 100.0 / NULLIF(COUNT(*), 0) AS percentage FROM exploitations;",
    "percentage_solar": "SELECT COUNT(DISTINCT ex.id) * 100.0 / (SELECT COUNT(*) FROM exploitations) AS percentage FROM exploitations ex JOIN sources_energie se ON se.exploitation_id = ex.id JOIN source_energie_type st ON se.type_source_id = st.id WHERE st.nom_fr ILIKE '%solaire%';",
    "percentage_female": "SELECT COUNT(CASE WHEN s.nom_fr ILIKE '%feminin%' THEN 1 END) * 100.0 / COUNT(*) AS percentage FROM exploitants e JOIN sexe s ON e.sexe_id = s.id;",
    "percentage_university": "SELECT COUNT(CASE WHEN n.nom_fr ILIKE '%universitaire%' THEN 1 END) * 100.0 / COUNT(*) AS percentage FROM exploitants e JOIN niveau_instruction n ON e.niveau_instruction_id = n.id;",
    "percentage_equipment": "SELECT COUNT(DISTINCT ex.id) * 100.0 / (SELECT COUNT(*) FROM exploitations) AS percentage FROM exploitations ex JOIN materiels m ON m.recensement_id IN (SELECT id FROM recensements WHERE exploitation_id = ex.id);",
    "percentage_cattle": "SELECT SUM(CASE WHEN ta.nom_fr ILIKE '%bovin%' THEN c.nombre_total ELSE 0 END) * 100.0 / SUM(c.nombre_total) AS percentage FROM cheptel c JOIN type_animal ta ON c.animal_type_id = ta.id;",
    "avg_farmer_age": "SELECT ROUND(AVG(EXTRACT(YEAR FROM AGE(NOW(), date_naissance))), 1) AS avg_age FROM exploitants WHERE date_naissance IS NOT NULL;",
    "avg_farmer_age_in_wilaya": lambda name: f"SELECT ROUND(AVG(EXTRACT(YEAR FROM AGE(NOW(), e.date_naissance))), 1) AS avg_age FROM exploitants e JOIN exploitations ex ON ex.exploitant_id = e.id JOIN communes c ON ex.commune_id = c.id JOIN wilayas w ON c.wilaya_id = w.id WHERE w.nom_fr ILIKE '%{name}%' OR w.nom_ar LIKE '%{name}%';",

    "year_filter_farms": "SELECT COUNT(*) FROM exploitations ex JOIN recensements r ON r.exploitation_id = ex.id JOIN recensement_campagne rc ON r.campagne_id = rc.id WHERE rc.annee = 2025;",
    
    "wells_total": "SELECT COALESCE(SUM(oe.nombre), 0) FROM ouvrages_eau oe JOIN type_ouvrage_eau toe ON oe.type_ouvrage_id = toe.id WHERE toe.nom_fr = 'Puits';",
    "sheep_total": "SELECT COALESCE(SUM(c.nombre_total), 0) FROM cheptel c JOIN type_animal ta ON c.animal_type_id = ta.id WHERE ta.nom_fr = 'Ovins';",
    "goat_total": "SELECT COALESCE(SUM(c.nombre_total), 0) FROM cheptel c JOIN type_animal ta ON c.animal_type_id = ta.id WHERE ta.nom_fr = 'Caprins';",
    "horse_total": "SELECT COALESCE(SUM(c.nombre_total), 0) FROM cheptel c JOIN type_animal ta ON c.animal_type_id = ta.id WHERE ta.nom_fr = 'Equins';",
    "mule_total": "SELECT COALESCE(SUM(c.nombre_total), 0) FROM cheptel c JOIN type_animal ta ON c.animal_type_id = ta.id WHERE ta.nom_fr = 'Mulets';",
    "cultures_total": "SELECT COUNT(*) FROM cultures c;",
    "cultures_by_category": "SELECT cc.nom_fr, SUM(c.surface_sec + COALESCE(c.surface_irrigue, 0)) FROM cultures c JOIN type_culture tc ON c.type_culture_id = tc.id JOIN categorie_culture cc ON tc.categorie_id = cc.id GROUP BY cc.nom_fr;",
    "buildings_by_category": "SELECT cb.nom_fr AS category, SUM(b.surface) AS total_surface, SUM(b.nombre) AS total_count FROM batiments b JOIN categorie_batiment cb ON b.type_batiment_id = cb.id JOIN recensements r ON b.recensement_id = r.id GROUP BY cb.nom_fr ORDER BY total_surface DESC;",
    "percentage_statistics": "SELECT 'Farms with electricity' AS indicator, COUNT(CASE WHEN acces_reseau_electrique = TRUE THEN 1 END) * 100.0 / NULLIF(COUNT(*), 0) AS pct FROM exploitations UNION ALL SELECT 'Farms with internet', COUNT(CASE WHEN acces_internet = TRUE THEN 1 END) * 100.0 / NULLIF(COUNT(*), 0) FROM exploitations UNION ALL SELECT 'Female farmers', COUNT(CASE WHEN s.nom_fr ILIKE '%feminin%' THEN 1 END) * 100.0 / COUNT(*) FROM exploitants e JOIN sexe s ON e.sexe_id = s.id;",
    "total_superficie": "SELECT SUM(superficie_non_batie) AS total_hectares FROM exploitations;",
}


# Template answer templates for localized responses (no LLM needed)
ANSWER_TEMPLATES = {
    "count_wilayas": {"ar": "عدد الولايات في الجزائر هو {}.", "fr": "Le nombre de wilayas en Algérie est {}.", "en": "The number of wilayas in Algeria is {}."},
    "list_wilayas": {"ar": "قائمة الولايات: {}", "fr": "Liste des wilayas: {}", "en": "List of wilayas: {}"},
    "count_communes": {"ar": "عدد البلديات هو {}.", "fr": "Le nombre de communes est {}.", "en": "The number of communes is {}."},
    "count_exploitations": {"ar": "عدد المستغلات الزراعية هو {}.", "fr": "Le nombre d'exploitations agricoles est {}.", "en": "The number of farms is {}."},
    "count_exploitants": {"ar": "عدد المستغلين هو {}.", "fr": "Le nombre d'exploitants est {}.", "en": "The number of farmers is {}."},
    "exploitants_male": {"ar": "عدد المستغلين الذكور هو {}.", "fr": "Le nombre d'exploitants masculins est {}.", "en": "The number of male farmers is {}."},
    "exploitants_female": {"ar": "عدد المستغلات الإناث هو {}.", "fr": "Le nombre d'exploitantes féminines est {}.", "en": "The number of female farmers is {}."},
    "farms_with_tractors": {"ar": "عدد المستغلات التي تمتلك جرارات هو {}.", "fr": "Le nombre d'exploitations avec tracteurs est {}.", "en": "The number of farms with tractors is {}."},
    "wells_total": {"ar": "إجمالي عدد الآبار هو {}.", "fr": "Le nombre total de puits est {}.", "en": "The total number of wells is {}."},
    "sheep_total": {"ar": "إجمالي عدد الأغنام هو {}.", "fr": "Le nombre total d'ovins est {}.", "en": "The total number of sheep is {}."},
    "cattle_total": {"ar": "إجمالي عدد الأبقار هو {}.", "fr": "Le nombre total de bovins est {}.", "en": "The total number of cattle is {}."},
    "goat_total": {"ar": "إجمالي عدد الماعز هو {}.", "fr": "Le nombre total de caprins est {}.", "en": "The total number of goats is {}."},
    "beehives": {"ar": "إجمالي عدد خلايا النحل هو {}.", "fr": "Le nombre total de ruches est {}.", "en": "The total number of beehives is {}."},
    "cultures_total": {"ar": "إجمالي عدد المحاصيل هو {}.", "fr": "Le nombre total de cultures est {}.", "en": "The total number of crops is {}."},
    "avg_farm_size": {"ar": "متوسط حجم المستغلة الزراعية هو {}.", "fr": "La taille moyenne d'une exploitation est {}.", "en": "The average farm size is {}."},
    "avg_farmer_age": {"ar": "متوسط عمر المستغلين هو {} سنة.", "fr": "L'âge moyen des exploitants est {} ans.", "en": "The average farmer age is {} years."},
    "percentage_electricity": {"ar": "نسبة المستغلات المتصلة بالكهرباء هي {}%.", "fr": "Le pourcentage d'exploitations avec électricité est {}%.", "en": "The percentage of farms with electricity is {}%."},
    "percentage_internet": {"ar": "نسبة المستغلات المتصلة بالإنترنت هي {}%.", "fr": "Le pourcentage d'exploitations avec internet est {}%.", "en": "The percentage of farms with internet is {}%."},
    "total_superficie": {"ar": "إجمالي المساحة الزراعية هو {} هكتار.", "fr": "La superficie agricole totale est de {} hectares.", "en": "The total agricultural area is {} hectares."},
    "exploitants_in_wilaya": {"ar": "عدد المستغلين في الولاية هو {}.", "fr": "Le nombre d'exploitants dans la wilaya est {}.", "en": "The number of farmers in the wilaya is {}."},
}

def get_answer_template(template_key: str, lang: str, value) -> Optional[str]:
    t = ANSWER_TEMPLATES.get(template_key)
    if t:
        template_str = t.get(lang, t.get("en"))
        if template_str:
            return template_str.format(value)
    return None

QUESTION_PATTERNS = {
    (r"الولايات", r"كم عدد الولايات", r"عدد الولايات"): "count_wilayas",
    (r"البلديات", r"كم عدد البلديات", r"عدد البلديات"): "count_communes",
    (r"المزارع", r"كم مزارع", r"عدد المزارع"): "count_exploitations",
    (r"المستغلين", r"كم مستغل", r"عدد المستغلين"): "count_exploitants",
    (r"الذكور", r"كم ذكور", r"عدد الذكور"): "exploitants_male",
    (r"الإناث", r"كم إناث", r"عدد الإناث"): "exploitants_female",
    (r"الجرارات", r"كم جرار", r"عدد الجرارات"): "farms_with_tractors",
    (r"الآبار", r"كم بئر", r"عدد الآبار"): "wells_total",
    (r"الأغنام", r"كم sheep", r"عدد الأغنام"): "sheep_total",
    (r"الأبقار", r"كم بقر", r"عدد الأبقار"): "cattle_total",
    (r"الماعز", r"كم ماعز", r"عدد الماعز"): "goat_total",
    (r"الجميل", r"كم جميل"): "horse_total",
    (r"الخيل", r"كم خيل"): "mule_total",
    (r"النحل", r"كم النحل", r"عدد خلايا النحل"): "beehives",
    (r"الزرع", r"كم زرع", r"عدد المحاصيل"): "cultures_total",
    (r"التعليمي", r"المستغلون حسب", r"المستوى التعليمي"): "exploitants_by_education",
    (r"الولاية", r"حسب الولاية", r"توزيع.*الولاية"): "exploitations_by_wilaya",
    (r"متوسط", r"حجم", r"متوسط المساحة", r"المساحة.*المتوسط"): "avg_farm_size",
    (r"الكهرب", r"نسبة الكهرباء", r"الكهرباء"): "percentage_electricity",
    (r"الإنترنت", r"نسبة الإنترنت"): "percentage_internet",
    (r"الماشية", r"حسب النوع", r"المواشي"): "livestock_by_type",
    (r"livestock.*commune", r"cheptel.*commune", r"الماشية.*بلدية"): "livestock_by_commune",
    (r"livestock.*wilaya", r"cheptel.*wilaya", r"الماشية.*ولاية", r"أكثر.*ولاية.*أغنام", r"أكثر.*ولاية.*مواشي", r"أكثر.*ولاية.*حيوان", r"ولاية.*أغنام", r"ولاية.*مواشي", r"أغنام.*ولاية", r"تربية.*أغنام"): "livestock_by_wilaya",
    (r"mechanization.*wilaya", r"mechanisation.*wilaya", r"tractors?.*wilaya", r"tracteurs?.*wilaya", r"الآلات.*ولاية", r"الجرارات.*ولاية", r"index.*wilaya"): "mechanization_by_wilaya",
    (r"total.*tractor", r"number.*tractor", r"how many.*tractor", r"count.*tractor", r"tractors?$"): "farms_with_tractors",
    (r"average age.*farmer.*(wilaya|tiaret|oran|algers|blida)", r"avg.*age.*farmer.*(wilaya|tiaret|oran|algers|blida)", r"معدل عمر.*ولاية"): "avg_farmer_age_in_wilaya",
    (r"average age.*farmer", r"avg.*age.*farmer", r"معدل عمر", r"age.*moyen.*exploitant"): "avg_farmer_age",
    (r"المحاصيل", r"حسب الفئة"): "cultures_by_category",
    (r"bâtiments? par catégorie", r"buildings? by category", r"مباني.*فئة", r"batiment.*categorie"): "buildings_by_category",
    (r"النمو", r"معدل النمو"): "growth_rate_yoy",
    (r"الترتيب", r"ترتيب"): "ranking_wilaya_farms",
    (r"الانحراف", r"معياري"): "stddev_farm_sizes",
    (r"التراكمي", r"مجموع"): "running_total_by_year",
    (r"أعلى 5", r"أعلى ولايات"): "ranking_wilaya_farms",
    (r"النشاط الاقتصادي", r"النشاط"): "farms_by_activity",
    # New patterns for area/superficie
    (r"المساحة", r"superficie", r"هكتار", r"hectare", r"مساحة", r"الأراضي", r"إجمالي المساحة", r"total.*area", r"land.*area"): "total_superficie",
    (r"الري", r"مسقية", r"irrigu", r"irrigation"): "percentage_irrigation",
    (r"مساحة المباني", r"bâtiment", r"batiment", r"building.*area"): "buildings_by_category",
    (r"نسبة", r"pourcentage", r"percentage"): "percentage_statistics",
    (r"الحملات", r"campagne", r"campaign"): "count_recensement_campagne",
    (r"الفلاحين", r"exploitants", r"farmers"): "count_exploitants",
    (r"الإناث.*فلاح", r"femme.*exploitant", r"women.*farmer"): "exploitants_female",
    (r"الذكور.*فلاح", r"homme.*exploitant", r"male.*farmer"): "exploitants_male",
    (r"مستثمرات\s+تيارت", r"count.*tiaret", r"في\s+تيارت", r"الفلاحين.*في\s+"): "exploitants_in_wilaya",
}


def match_template(question: str) -> Optional[str]:
    q_lower = question.lower()
    for patterns, template_key in QUESTION_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, q_lower, re.IGNORECASE):
                return template_key
    return None


def get_template_sql(question: str) -> Optional[str]:
    template_key = match_template(question)
    if not template_key:
        return None
    template = QUERY_TEMPLATES.get(template_key)
    if not template:
        return None

    if callable(template):
        # Extract wilaya name - handle multi-word names like "Tiaret"
        # Pattern: "in <name>" or "<name> wilaya" or "wilaya <name>"
        patterns = [
            r"in\s+([a-zA-Z\u0600-\u06FF\-]+)(?:\s+wilaya)?",
            r"([a-zA-Z\u0600-\u06FF\-]+)\s+wilaya",
            r"wilaya\s+([a-zA-Z\u0600-\u06FF\-]+)",
            r"ولاية\s+([a-zA-Z\u0600-\u06FF\-]+)",
            r"في\s+([a-zA-Z\u0600-\u06FF\-]+)",
            r"à\s+([a-zA-Z\u0600-\u06FF\-]+)",
            r"([\u0600-\u06FF\-]+)\s*$",  # Last word if Arabic (catch-all for wilaya names at end)
        ]
        wilaya_name = None
        for p in patterns:
            m = re.search(p, question, re.IGNORECASE)
            if m:
                wilaya_name = m.group(1).strip()
                break

        if wilaya_name:
            logger.info(f"[Template] Extracted wilaya name: {wilaya_name}")
            return template(wilaya_name)
        return None

    return template if isinstance(template, str) else None


TABLE_NAME_FIXES = {
    r"(\bFROM\s+)exploitation(\s|$|;)": r"\1exploitations\2",
    r"(\bJOIN\s+)exploitation(\s|$|;)": r"\1exploitations\2",
    r"(,\s+)exploitation(\s)": r"\1exploitations\2",
    r"(\bFROM\s+)exploitant(\s|$|;)": r"\1exploitants\2",
    r"(\bJOIN\s+)exploitant(\s|$|;)": r"\1exploitants\2",
    r"(\bFROM\s+)recensement(\s|$|;)": r"\1recensements\2",
    r"(\bJOIN\s+)recensement(\s|$|;)": r"\1recensements\2",
    r"(\bFROM\s+)commune(\s|$|;)": r"\1communes\2",
    r"(\bJOIN\s+)commune(\s|$|;)": r"\1communes\2",
    r"(\bFROM\s+)wilaya(\s|$|;)": r"\1wilayas\2",
    r"(\bJOIN\s+)wilaya(\s|$|;)": r"\1wilayas\2",
    r"(\bFROM\s+)materiel(\s|$|;)": r"\1materiels\2",
    r"(\bJOIN\s+)materiel(\s|$|;)": r"\1materiels\2",
    r"(\bFROM\s+)batiment(\s|$|;)": r"\1batiments\2",
    r"(\bJOIN\s+)batiment(\s|$|;)": r"\1batiments\2",
    r"(\bFROM\s+)culture(\s|$|;)": r"\1cultures\2",
    r"(\bJOIN\s+)culture(\s|$|;)": r"\1cultures\2",
}

def fix_table_names(sql: str) -> str:
    for pattern, replacement in TABLE_NAME_FIXES.items():
        sql = re.sub(pattern, replacement, sql, flags=re.IGNORECASE)
    return sql


def validate_sql(sql: str) -> Tuple[bool, Optional[str]]:
    if not sql or not sql.strip():
        return False, "Empty SQL query"
    
    sql = fix_table_names(sql)
    sql_clean = sql.strip()
    sql_clean = re.sub(r"--.*$", "", sql_clean, flags=re.MULTILINE)
    sql_clean = re.sub(r"/\*.*?\*/", "", sql_clean, flags=re.DOTALL)
    sql_clean = sql_clean.strip()
    
    if not (sql_clean.upper().startswith("SELECT") or sql_clean.upper().startswith("WITH")):
        return False, "Query must start with SELECT or WITH"
    
    dangerous = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE", "GRANT", "REVOKE", "COMMIT", "CREATE", "REPLACE", "MERGE"]
    for keyword in dangerous:
        if re.search(rf"\b{keyword}\b", sql_clean, re.IGNORECASE):
            return False, f"Dangerous keyword: {keyword}"
    
    if ";" in sql_clean[:-1] if sql_clean.endswith(";") else ";" in sql_clean:
        semicolons = [i for i, c in enumerate(sql_clean) if c == ";"]
        if semicolons and semicolons[-1] != len(sql_clean) - 1:
            return False, "Semicolons only allowed at end"
    
    return True, None


def extract_sql_from_llm(output: str) -> Optional[str]:
    if not output:
        return None
    
    output = output.strip()
    output = re.sub(r"^```sql\s*", "", output, flags=re.IGNORECASE)
    output = re.sub(r"^```\s*", "", output)
    output = re.sub(r"\s*```$", "", output)
    
    lines = output.split("\n")
    sql_lines = []
    in_sql = False
    
    for line in lines:
        stripped = line.strip()
        if stripped.upper().startswith("SELECT") or stripped.upper().startswith("WITH"):
            in_sql = True
        if in_sql:
            clean_line = re.sub(r"--.*$", "", stripped)
            if clean_line.strip():
                sql_lines.append(clean_line.strip())
    
    if not sql_lines:
        return None
    
    sql = " ".join(sql_lines)
    sql = re.sub(r";\s*$", "", sql)
    sql = re.sub(r"--.*$", "", sql)
    sql = sql.strip()
    
    if sql.upper().startswith("SELECT") or sql.upper().startswith("WITH"):
        return sql
    
    return None


ARABIC_TRANSLATIONS = {
    "عدد الولايات": "SELECT COUNT(*) FROM wilayas",
    "عدد البلديات": "SELECT COUNT(*) FROM communes",
    "عدد المزارع": "SELECT COUNT(*) FROM exploitations",
    "عدد المستغلين": "SELECT COUNT(*) FROM exploitants",
    "كم عدد الولايات": "SELECT COUNT(*) FROM wilayas",
    "كم عدد البلديات": "SELECT COUNT(*) FROM communes",
    "كم مزارع": "SELECT COUNT(*) FROM exploitations",
    "كم مستغل": "SELECT COUNT(*) FROM exploitants",
    "الذكور": "Masculin",
    "الإناث": "Féminin",
    "عدد الذكور": "SELECT COUNT(*) FROM exploitants e JOIN sexe s ON e.sexe_id = s.id WHERE s.nom_fr = 'Masculin'",
    "عدد الإناث": "SELECT COUNT(*) FROM exploitants e JOIN sexe s ON e.sexe_id = s.id WHERE s.nom_fr = 'Féminin'",
    "جرارات": "Tracteur",
    "بئر": "Puits",
    "أغنام": "Ovins",
    "بقر": "Bovins",
    "ماعز": "Caprins",
    "sheep": "Ovins",
    "cattle": "Bovins",
    "tractor": "Tracteur",
    "well": "Puits",
}


def build_sql_prompt(question: str, year: int = None) -> str:
    year_context = f" (year={year})" if year else ""
    return f"""Generate a PostgreSQL query for the Algerian Agricultural Census.

SCHEMA:
wilayas(id,code,nom_fr,nom_ar)
communes(id,wilaya_id,nom_fr,nom_ar) -- FK: communes.wilaya_id -> wilayas.id
exploitants(id,nom_fr,nom_ar,prenom_fr,prenom_ar,sexe_id,date_naissance,niveau_instruction_id,formation_agricole_id,type_assurance_id,inscrit_chambre_agri,beneficie_dispositif_social,issu_famille_agricole) -- NO commune_id/wilaya_id!
exploitations(id,exploitant_id,commune_id,nom_exploitation_fr,superficie_batie,superficie_non_batie,acces_reseau_electrique,acces_internet,statut_juridique_id,activite_exploitation_id) -- FK: exploitant_id->exploitants.id, commune_id->communes.id
recensements(id,campagne_id,exploitation_id), recensement_campagne(id,nom_fr,nom_ar,annee)
sexe(id,nom_fr,nom_ar), niveau_instruction(id,nom_fr,nom_ar), type_animal(id,nom_fr,nom_ar)
cheptel(recensement_id,animal_type_id,nombre_total,nb_femelle), type_materiel(id,nom_fr,nom_ar)
materiels(recensement_id,type_materiel_id,nombre), type_arbre(id,nom_fr,nom_ar)
arbres(recensement_id,type_arbre_id,nombre), type_culture(id,nom_fr,nom_ar,categorie_id)
cultures(recensement_id,type_culture_id,surface_sec,surface_irrigue)
irrigation(recensement_id,mode_irrigation_id,surface)
ouvrages_eau(recensement_id,type_ouvrage_id,nombre), type_ouvrage_eau(id,nom_fr,nom_ar)
sources_energie(exploitation_id,type_source_id), source_energie_type(id,nom_fr,nom_ar)
apiculture(recensement_id,type_ruche_id,nb_ruches_total,nb_ruches_pleine)
batiments(recensement_id,type_batiment_id,surface,nombre), categorie_batiment(id,nom_fr,nom_ar)
intrants(recensement_id,engrais_azotes,engrais_phosphates,engrais_mineraux)
formation_agricole(id,nom_fr,nom_ar), type_assurance(id,nom_fr,nom_ar)
type_activite(id,nom_fr,nom_ar), statut_juridique(id,nom_fr,nom_ar)

KEY RULES:
1. exploitants has NO commune_id or wilaya_id! Join chain: exploitants->exploitations->communes->wilayas using: FROM exploitants exp JOIN exploitations ex ON exp.id=ex.exploitant_id JOIN communes com ON ex.commune_id=com.id JOIN wilayas wil ON com.wilaya_id=wil.id
2. Use COALESCE(SUM(col),0) for totals, NULLIF(col,0) to avoid division by zero
3. English->French mapping: sheep=Ovins, cattle=Bovins, goats=Caprins, tractor=Tracteur, well=Puits
4. sexe.nom_fr values: 'Masculin','Féminin'. niveau_instruction.nom_fr: 'Aucun','Primaire','Moyen','Secondaire','Universitaire'
5. 'date_naissance'=birth date, 'annee'=census year{year_context}
6. Output ONLY the SQL (no markdown, no explanation)
7. CRITICAL: 'superficie' or 'area' or 'hectares' or 'هكتار' or 'مساحة' ALWAYS refers to exploitations.superficie_batie or exploitations.superficie_non_batie. NEVER use cheptel table for area queries!
8. For 'total agricultural area' use: SELECT SUM(superficie_non_batie) AS total_hectares FROM exploitations;
9. CRITICAL: The table name is ALWAYS 'exploitations' (plural, with trailing 's'). NEVER write 'FROM exploitation' (singular). The correct form is 'FROM exploitations'.
10. CRITICAL: All table names ending in 's' (exploitations, exploitants, recensements, wilayas, communes, cheptel, cultures, materiels, batiments) must keep their exact plural form. 'sources_energie' is also correct (without trailing 's' on 'source').

EXAMPLES:
- Total farms: SELECT COUNT(*) FROM exploitations;
- Farms by wilaya: SELECT w.nom_fr,COUNT(ex.id) FROM wilayas w JOIN communes c ON c.wilaya_id=w.id JOIN exploitations ex ON ex.commune_id=c.id GROUP BY w.nom_fr;
- Total cattle: SELECT COALESCE(SUM(ch.nombre_total),0) FROM cheptel ch JOIN type_animal ta ON ch.animal_type_id=ta.id WHERE ta.nom_fr='Bovins';
- Male farmers: SELECT COUNT(*) FROM exploitants e JOIN sexe s ON e.sexe_id=s.id WHERE s.nom_fr='Masculin';
- Avg farmer age: SELECT ROUND(AVG(EXTRACT(YEAR FROM AGE(exp.date_naissance))),1) FROM exploitants exp;
- Livestock by commune: SELECT com.nom_fr,COALESCE(SUM(ch.nombre_total),0) FROM communes com LEFT JOIN exploitations ex ON ex.commune_id=com.id LEFT JOIN recensements r ON r.exploitation_id=ex.id LEFT JOIN cheptel ch ON ch.recensement_id=r.id GROUP BY com.nom_fr;
- Running total by year: SELECT rc.annee,COUNT(ex.id),SUM(COUNT(ex.id))OVER(ORDER BY rc.annee) FROM recensement_campagne rc JOIN recensements r ON rc.id=r.campagne_id JOIN exploitations ex ON r.exploitation_id=ex.id GROUP BY rc.annee;
- Percentage with electricity: SELECT COUNT(CASE WHEN acces_reseau_electrique THEN 1 END)*100.0/NULLIF(COUNT(*),0) FROM exploitations;

Q: {question}
A:"""


def generate_sql_with_llm(question: str, model: str = PRIMARY_MODEL, year: int = None) -> Tuple[Optional[str], bool]:
    # Build prompt and try LLM first
    prompt = build_sql_prompt(question, year)
    timeout = int(os.getenv("OLLAMA_TIMEOUT", "90"))

    try:
        response = requests.post(OLLAMA_URL, json={"model": model, "prompt": prompt, "stream": False, "options": {"temperature": 0.1, "top_p": 0.9, "num_predict": 512}}, timeout=timeout)
        response.raise_for_status()
        try:
            result = response.json()
        except Exception:
            logger.error(f"Ollama returned non-JSON response: {response.text[:200]}")
            # Try template as fallback
            template_sql = get_template_sql(question)
            if template_sql:
                logger.info(f"[SQL] LLM failed, fallback to TEMPLATE for: {question[:50]}")
                return template_sql, True
            return None, False

        llm_output = result.get("response", "")
        sql = extract_sql_from_llm(llm_output)

        if sql:
            is_valid, error = validate_sql(sql)
            if is_valid:
                logger.info(f"[SQL] LLM generated valid SQL: {sql[:80]}...")
                return sql, False
            else:
                logger.warning(f"[SQL] LLM generated invalid SQL: {error}")

        # LLM failed or returned invalid SQL, try template as fallback
        template_sql = get_template_sql(question)
        if template_sql:
            logger.info(f"[SQL] LLM failed, fallback to TEMPLATE for: {question[:50]}")
            return template_sql, True

        return None, False

    except Exception as e:
        logger.error(f"LLM error: {e}")
        # Try template as fallback
        template_sql = get_template_sql(question)
        if template_sql:
            logger.info(f"[SQL] LLM exception, fallback to TEMPLATE for: {question[:50]}")
            return template_sql, True
        return None, False


def retry_with_fallback(question: str, max_retries: int = 2, year: int = None) -> Optional[str]:
    # First, try LLM models
    models = [PRIMARY_MODEL]
    if FALLBACK_MODEL and FALLBACK_MODEL != PRIMARY_MODEL:
        models.append(FALLBACK_MODEL)
    
    for model in models:
        for _ in range(max_retries):
            sql, used_template = generate_sql_with_llm(question, model, year)
            if sql:
                is_valid, error = validate_sql(sql)
                if is_valid:
                    logger.info(f"[SQL] Using LLM ({model}) for: {question[:50]}")
                    return sql
                else:
                    logger.warning(f"[SQL] Invalid SQL from {'TEMPLATE' if used_template else 'LLM'}: {error}")
    
    # LLM failed, try template as final fallback
    template_sql = get_template_sql(question)
    if template_sql:
        is_valid, error = validate_sql(template_sql)
        if is_valid:
            logger.info(f"[SQL] LLM failed, using TEMPLATE fallback for: {question[:50]}")
            return template_sql
        else:
            logger.warning(f"[SQL] Template SQL also invalid: {error}")
    
    logger.warning(f"[SQL] No SQL generated for: {question[:50]}")
    return None