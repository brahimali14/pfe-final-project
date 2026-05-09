-- Performance indexes for high-volume tables and frequent joins/filters.
-- Safe to run multiple times.

-- Exploitants
CREATE INDEX IF NOT EXISTS idx_exploitants_nin ON exploitants(nin);
CREATE INDEX IF NOT EXISTS idx_exploitants_nis ON exploitants(nis);
CREATE INDEX IF NOT EXISTS idx_exploitants_sexe_id ON exploitants(sexe_id);
CREATE INDEX IF NOT EXISTS idx_exploitants_niveau_instruction_id ON exploitants(niveau_instruction_id);
CREATE INDEX IF NOT EXISTS idx_exploitants_formation_agricole_id ON exploitants(formation_agricole_id);
CREATE INDEX IF NOT EXISTS idx_exploitants_type_assurance_id ON exploitants(type_assurance_id);
CREATE INDEX IF NOT EXISTS idx_exploitants_nature_exploitant_id ON exploitants(nature_exploitant_id);

-- Exploitations
CREATE INDEX IF NOT EXISTS idx_exploitations_exploitant_id ON exploitations(exploitant_id);
CREATE INDEX IF NOT EXISTS idx_exploitations_commune_id ON exploitations(commune_id);
CREATE INDEX IF NOT EXISTS idx_exploitations_statut_juridique_id ON exploitations(statut_juridique_id);
CREATE INDEX IF NOT EXISTS idx_exploitations_activite_exploitation_id ON exploitations(activite_exploitation_id);
CREATE INDEX IF NOT EXISTS idx_exploitations_type_telephone_id ON exploitations(type_telephone_id);

-- Blocks and M2M tables
CREATE INDEX IF NOT EXISTS idx_blocks_exploitation_id ON blocks(exploitation_id);
CREATE INDEX IF NOT EXISTS idx_blocks_mode_exploi_id ON blocks(mode_exploi_id);
CREATE INDEX IF NOT EXISTS idx_blocks_statut_terre_id ON blocks(statut_terre_id);
CREATE INDEX IF NOT EXISTS idx_exploitation_accessibilite_accessibilite_id ON exploitation_accessibilite(accessibilite_id);
CREATE INDEX IF NOT EXISTS idx_sources_energie_type_source_id ON sources_energie(type_source_id);

-- Recensement core
CREATE INDEX IF NOT EXISTS idx_recensements_campagne_id ON recensements(campagne_id);
CREATE INDEX IF NOT EXISTS idx_recensements_exploitation_id ON recensements(exploitation_id);
CREATE INDEX IF NOT EXISTS idx_recensements_recenseur_id ON recensements(recenseur_id);
CREATE INDEX IF NOT EXISTS idx_recensements_controleur_id ON recensements(controleur_id);
CREATE INDEX IF NOT EXISTS idx_recensements_status_id ON recensements(status_id);
CREATE INDEX IF NOT EXISTS idx_recensements_date_recensement ON recensements(date_recensement);
CREATE INDEX IF NOT EXISTS idx_recensements_date_controle ON recensements(date_controle);

-- Recensement detail tables (reverse lookup indexes on second key)
CREATE INDEX IF NOT EXISTS idx_superficies_type_superficie_id ON superficies(type_superficie_id);
CREATE INDEX IF NOT EXISTS idx_cultures_type_culture_id ON cultures(type_culture_id);
CREATE INDEX IF NOT EXISTS idx_arbres_type_arbre_id ON arbres(type_arbre_id);
CREATE INDEX IF NOT EXISTS idx_cheptel_animal_type_id ON cheptel(animal_type_id);
CREATE INDEX IF NOT EXISTS idx_bovins_categorie_bovin_id ON bovins(categorie_bovin_id);
CREATE INDEX IF NOT EXISTS idx_aviculture_type_aviculture_id ON aviculture(type_aviculture_id);
CREATE INDEX IF NOT EXISTS idx_apiculture_type_ruche_id ON apiculture(type_ruche_id);
CREATE INDEX IF NOT EXISTS idx_batiments_type_batiment_id ON batiments(type_batiment_id);
CREATE INDEX IF NOT EXISTS idx_materiels_type_materiel_id ON materiels(type_materiel_id);
CREATE INDEX IF NOT EXISTS idx_main_oeuvre_type_travail_id ON main_oeuvre(type_travail_id);
CREATE INDEX IF NOT EXISTS idx_main_oeuvre_sexe_id ON main_oeuvre(sexe_id);
CREATE INDEX IF NOT EXISTS idx_main_oeuvre_type_temps_id ON main_oeuvre(type_temps_id);
CREATE INDEX IF NOT EXISTS idx_ouvrages_eau_type_ouvrage_id ON ouvrages_eau(type_ouvrage_id);
CREATE INDEX IF NOT EXISTS idx_irrigation_mode_irrigation_id ON irrigation(mode_irrigation_id);

-- Financing / insurance / environment detail tables (reverse lookup indexes)
CREATE INDEX IF NOT EXISTS idx_financements_type_financement_id ON financements(type_financement_id);
CREATE INDEX IF NOT EXISTS idx_credit_bancaire_type_credit_id ON credit_bancaire(type_credit_id);
CREATE INDEX IF NOT EXISTS idx_soutien_public_type_soutien_id ON soutien_public(type_soutien_id);
CREATE INDEX IF NOT EXISTS idx_assurances_agricoles_type_assurance_id ON assurances_agricoles(type_assurance_id);
CREATE INDEX IF NOT EXISTS idx_etablissements_proximite_type_etablissement_id ON etablissements_proximite(type_etablissement_id);
CREATE INDEX IF NOT EXISTS idx_ecoulements_produits_type_ecoulement_id ON ecoulements_produits(type_ecoulement_id);
CREATE INDEX IF NOT EXISTS idx_marches_produits_type_marche_id ON marches_produits(type_marche_id);
CREATE INDEX IF NOT EXISTS idx_organisations_agricoles_type_organisation_id ON organisations_agricoles(type_organisation_id);

-- Auth and session activity
CREATE INDEX IF NOT EXISTS idx_user_sessions_user_active ON user_sessions(user_id, is_active);
CREATE INDEX IF NOT EXISTS idx_user_sessions_refresh_expiry ON user_sessions(refresh_token_expires_at);
CREATE INDEX IF NOT EXISTS idx_password_reset_tokens_user_used ON password_reset_tokens(user_id, used_at);
