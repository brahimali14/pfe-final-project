CREATE OR REPLACE FUNCTION get_recensement_complet(
    rec_id INT,
    lang TEXT
)
RETURNS JSONB
LANGUAGE SQL
AS
$$

SELECT jsonb_build_object(

'info_recensement',

(
SELECT jsonb_build_object(

'id', r.id,

'campagne',
CASE WHEN lang='ar' THEN c.nom_ar ELSE c.nom_fr END,

'annee', c.annee,

'status',
CASE WHEN lang='ar' THEN s.nom_ar ELSE s.nom_fr END,

'date_recensement', r.date_recensement,
'date_controle', r.date_controle

)
FROM recensements r
LEFT JOIN recensement_campagne c ON c.id=r.campagne_id
LEFT JOIN recensement_status s ON s.id=r.status_id
WHERE r.id=rec_id
),

--------------------------------------------------
-- EXPLOITATION
--------------------------------------------------

'exploitation',

(
SELECT jsonb_build_object(

'id', e.id,

'nom',
CASE WHEN lang='ar' THEN e.nom_exploitation_ar ELSE e.nom_exploitation_fr END,

'district',
CASE WHEN lang='ar' THEN e.district_ar ELSE e.district_fr END,

'latitude', e.latitude,
'longitude', e.longitude,

'commune',
CASE WHEN lang='ar' THEN c.nom_ar ELSE c.nom_fr END,

'activite',
CASE WHEN lang='ar' THEN ta.nom_ar ELSE ta.nom_fr END

)
FROM exploitations e
LEFT JOIN communes c ON c.id=e.commune_id
LEFT JOIN type_activite ta ON ta.id=e.activite_exploitation_id
JOIN recensements r ON r.exploitation_id=e.id
WHERE r.id=rec_id
),

--------------------------------------------------
-- EXPLOITANT
--------------------------------------------------

'exploitant',

(
SELECT jsonb_build_object(

'id', ex.id,

'nom',
CASE WHEN lang='ar' THEN ex.nom_ar ELSE ex.nom_fr END,

'prenom',
CASE WHEN lang='ar' THEN ex.prenom_ar ELSE ex.prenom_fr END,

'telephone', ex.telephone,

'sexe',
CASE WHEN lang='ar' THEN s.nom_ar ELSE s.nom_fr END

)
FROM exploitants ex
JOIN exploitations e ON e.exploitant_id=ex.id
JOIN recensements r ON r.exploitation_id=e.id
LEFT JOIN sexe s ON s.id=ex.sexe_id
WHERE r.id=rec_id
),

--------------------------------------------------
-- SUPERFICIES
--------------------------------------------------

'superficies',

(
SELECT jsonb_agg(
jsonb_build_object(

'type',
CASE WHEN lang='ar' THEN ts.nom_ar ELSE ts.nom_fr END,

'sec', s.surface_sec,
'irrigue', s.surface_irrigue

)
)
FROM superficies s
JOIN type_superficie ts ON ts.id=s.type_superficie_id
WHERE s.recensement_id=rec_id
),

--------------------------------------------------
-- CULTURES
--------------------------------------------------

'cultures',

(
SELECT jsonb_agg(
jsonb_build_object(

'culture',
CASE WHEN lang='ar' THEN tc.nom_ar ELSE tc.nom_fr END,

'sec', c.surface_sec,
'irrigue', c.surface_irrigue,
'intercalaire', c.surface_intercalaire

)
)
FROM cultures c
JOIN type_culture tc ON tc.id=c.type_culture_id
WHERE c.recensement_id=rec_id
),

--------------------------------------------------
-- ARBRES
--------------------------------------------------

'arbres',

(
SELECT jsonb_agg(
jsonb_build_object(

'arbre',
CASE WHEN lang='ar' THEN ta.nom_ar ELSE ta.nom_fr END,

'nombre', a.nombre

)
)
FROM arbres a
JOIN type_arbre ta ON ta.id=a.type_arbre_id
WHERE a.recensement_id=rec_id
),

--------------------------------------------------
-- CHEPTEL
--------------------------------------------------

'cheptel',

(
SELECT jsonb_agg(
jsonb_build_object(

'animal',
CASE WHEN lang='ar' THEN ta.nom_ar ELSE ta.nom_fr END,

'total', ch.nombre_total,
'femelles', ch.nb_femelle

)
)
FROM cheptel ch
JOIN type_animal ta ON ta.id=ch.animal_type_id
WHERE ch.recensement_id=rec_id
),

--------------------------------------------------
-- BOVINS
--------------------------------------------------

'bovins',

(
SELECT jsonb_agg(
jsonb_build_object(

'categorie',
CASE WHEN lang='ar' THEN cb.nom_ar ELSE cb.nom_fr END,

'nombre', b.nombre

)
)
FROM bovins b
JOIN categorie_bovin cb ON cb.id=b.categorie_bovin_id
WHERE b.recensement_id=rec_id
),

--------------------------------------------------
-- AVICULTURE
--------------------------------------------------

'aviculture',

(
SELECT jsonb_agg(
jsonb_build_object(

'type',
CASE WHEN lang='ar' THEN av.nom_ar ELSE av.nom_fr END,

'ponte', a.nb_ponte,
'chaire', a.nb_chaire

)
)
FROM aviculture a
JOIN type_aviculture av ON av.id=a.type_aviculture_id
WHERE a.recensement_id=rec_id
),

--------------------------------------------------
-- APICULTURE
--------------------------------------------------

'apiculture',

(
SELECT jsonb_agg(
jsonb_build_object(

'type',
CASE WHEN lang='ar' THEN tr.nom_ar ELSE tr.nom_fr END,

'ruches_total', ap.nb_ruches_total,
'ruches_pleine', ap.nb_ruches_pleine

)
)
FROM apiculture ap
JOIN type_ruche tr ON tr.id=ap.type_ruche_id
WHERE ap.recensement_id=rec_id
),

--------------------------------------------------
-- BATIMENTS
--------------------------------------------------

'batiments',

(
SELECT jsonb_agg(
jsonb_build_object(

'type',
CASE WHEN lang='ar' THEN tb.nom_ar ELSE tb.nom_fr END,

'nombre', b.nombre,
'surface', b.surface

)
)
FROM batiments b
JOIN type_batiment tb ON tb.id=b.type_batiment_id
WHERE b.recensement_id=rec_id
),

--------------------------------------------------
-- MATERIELS
--------------------------------------------------

'materiels',

(
SELECT jsonb_agg(
jsonb_build_object(

'type',
CASE WHEN lang='ar' THEN tm.nom_ar ELSE tm.nom_fr END,

'nombre', m.nombre

)
)
FROM materiels m
JOIN type_materiel tm ON tm.id=m.type_materiel_id
WHERE m.recensement_id=rec_id
),

--------------------------------------------------
-- IRRIGATION
--------------------------------------------------

'irrigation',

(
SELECT jsonb_agg(
jsonb_build_object(

'mode',
CASE WHEN lang='ar' THEN mi.nom_ar ELSE mi.nom_fr END,

'surface', i.surface

)
)
FROM irrigation i
JOIN mode_irrigation mi ON mi.id=i.mode_irrigation_id
WHERE i.recensement_id=rec_id
),

--------------------------------------------------
-- OUVRAGES EAU
--------------------------------------------------

'ouvrages_eau',

(
SELECT jsonb_agg(
jsonb_build_object(

'type',
CASE WHEN lang='ar' THEN oe.nom_ar ELSE oe.nom_fr END,

'nombre', o.nombre

)
)
FROM ouvrages_eau o
JOIN type_ouvrage_eau oe ON oe.id=o.type_ouvrage_id
WHERE o.recensement_id=rec_id
),

--------------------------------------------------
-- INTRANTS
--------------------------------------------------

'intrants',

(
SELECT to_jsonb(i)
FROM intrants i
WHERE i.recensement_id=rec_id
)

);

$$;

SELECT get_recensement_complet(1,'ar');