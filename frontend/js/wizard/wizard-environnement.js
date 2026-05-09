(function () {
    function t(key) {
        return (window.I18n && typeof window.I18n.t === "function") ? window.I18n.t(key) : key;
    }

    function esc(value) {
        return String(value == null ? "" : value)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/\"/g, "&quot;");
    }

    async function ensureRefs(state) {
        var section = state.dossier.sections.environnement;
        if (!section.typeEcoulements) {
            var ecoulements = await Api.request("/type_ecoulements/");
            section.typeEcoulements = Array.isArray(ecoulements) ? ecoulements : [];
        }
        if (!section.typeMarches) {
            var marches = await Api.request("/type_marches/");
            section.typeMarches = Array.isArray(marches) ? marches : [];
        }
        if (!section.typeOrganisations) {
            var organisations = await Api.request("/type_organisations_agricoles/");
            section.typeOrganisations = Array.isArray(organisations) ? organisations : [];
        }
        if (!section.typeEtablissements) {
            var etablissements = await Api.request("/type_etablissements_proximite/");
            section.typeEtablissements = Array.isArray(etablissements) ? etablissements : [];
        }

        if (!Array.isArray(section.ecoulementTypeIds)) section.ecoulementTypeIds = [];
        if (!Array.isArray(section.marcheTypeIds)) section.marcheTypeIds = [];
        if (!Array.isArray(section.organisationTypeIds)) section.organisationTypeIds = [];
        if (!Array.isArray(section.etablissementTypeIds)) section.etablissementTypeIds = [];
    }

    function renderCheckList(items, cls, checkedIds) {
        return "<div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px;'>" + items.map(function (item) {
            return "<label style='display:flex;gap:8px;align-items:center;'><input class='" + cls + "' data-id='" + item.id + "' type='checkbox' " + (checkedIds.indexOf(item.id) !== -1 ? "checked" : "") + ">" + esc(item.nom_fr || item.nom_ar || item.id) + "</label>";
        }).join("") + "</div>";
    }

    function collectChecked(selector) {
        var ids = [];
        document.querySelectorAll(selector).forEach(function (node) {
            if (node.checked) ids.push(parseInt(node.getAttribute("data-id"), 10));
        });
        return ids.filter(function (id) { return Number.isFinite(id); });
    }

    function render(state) {
        var section = state.dossier.sections.environnement;
        if (!(section.typeEcoulements || []).length) {
            return "<div class='table-state-cell'>" + t("wizard_loading_environment_refs") + "</div>";
        }

        return ""
            + "<h4 style='margin:0 0 8px;'>" + t("wizard_product_channels") + "</h4>"
            + renderCheckList(section.typeEcoulements || [], "wiz-eco", section.ecoulementTypeIds || [])
            + "<h4 style='margin:12px 0 8px;'>" + t("wizard_product_markets") + "</h4>"
            + renderCheckList(section.typeMarches || [], "wiz-mar", section.marcheTypeIds || [])
            + "<h4 style='margin:12px 0 8px;'>" + t("wizard_agri_organizations") + "</h4>"
            + renderCheckList(section.typeOrganisations || [], "wiz-org", section.organisationTypeIds || [])
            + "<h4 style='margin:12px 0 8px;'>" + t("wizard_nearby_establishments") + "</h4>"
            + renderCheckList(section.typeEtablissements || [], "wiz-etb", section.etablissementTypeIds || []);
    }

    function bind(state, markDirty) {
        var section = state.dossier.sections.environnement || {};
        var needsRefresh = !((section.typeEcoulements || []).length) || !((section.typeMarches || []).length);
        ensureRefs(state).then(function () {
            if (needsRefresh && window.CensusWizardCore) {
                window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
            }
        }).catch(function (err) {
            console.error(err);
        });

        document.querySelectorAll("#wizard-step-body input[type='checkbox']").forEach(function (input) {
            input.addEventListener("change", markDirty);
        });
    }

    function collect(state) {
        var section = state.dossier.sections.environnement;
        section.ecoulementTypeIds = collectChecked(".wiz-eco");
        section.marcheTypeIds = collectChecked(".wiz-mar");
        section.organisationTypeIds = collectChecked(".wiz-org");
        section.etablissementTypeIds = collectChecked(".wiz-etb");
    }

    async function persist(state, recensementId) {
        var section = state.dossier.sections.environnement;
        var i;
        var rows = await Promise.all([
            Api.request("/environnements/ecoulements-produits/?recensement_id=" + recensementId),
            Api.request("/environnements/marches-produits/?recensement_id=" + recensementId),
            Api.request("/environnements/organisations-agricoles/?recensement_id=" + recensementId),
            Api.request("/environnements/etablissements-proximite/?recensement_id=" + recensementId)
        ]);
        var existingEcoulements = (Array.isArray(rows[0]) ? rows[0] : []);
        var existingMarches = (Array.isArray(rows[1]) ? rows[1] : []);
        var existingOrganisations = (Array.isArray(rows[2]) ? rows[2] : []);
        var existingEtablissements = (Array.isArray(rows[3]) ? rows[3] : []);

        for (i = 0; i < (section.ecoulementTypeIds || []).length; i += 1) {
            var ecId = section.ecoulementTypeIds[i];
            try {
                await Api.request("/environnements/ecoulements-produits/" + recensementId + "/" + ecId, { method: "PUT", silent: true, body: {} });
            } catch (err) {
                if (err && err.status !== 404) throw err;
                await Api.request("/environnements/ecoulements-produits/", { method: "POST", body: { recensement_id: recensementId, type_ecoulement_id: ecId } });
            }
        }

        for (i = 0; i < (section.marcheTypeIds || []).length; i += 1) {
            var maId = section.marcheTypeIds[i];
            try {
                await Api.request("/environnements/marches-produits/" + recensementId + "/" + maId, { method: "PUT", silent: true, body: {} });
            } catch (err2) {
                if (err2 && err2.status !== 404) throw err2;
                await Api.request("/environnements/marches-produits/", { method: "POST", body: { recensement_id: recensementId, type_marche_id: maId } });
            }
        }

        for (i = 0; i < (section.organisationTypeIds || []).length; i += 1) {
            var orgId = section.organisationTypeIds[i];
            try {
                await Api.request("/environnements/organisations-agricoles/" + recensementId + "/" + orgId, { method: "PUT", silent: true, body: {} });
            } catch (err3) {
                if (err3 && err3.status !== 404) throw err3;
                await Api.request("/environnements/organisations-agricoles/", { method: "POST", body: { recensement_id: recensementId, type_organisation_id: orgId } });
            }
        }

        for (i = 0; i < (section.etablissementTypeIds || []).length; i += 1) {
            var etbId = section.etablissementTypeIds[i];
            try {
                await Api.request("/environnements/etablissements-proximite/" + recensementId + "/" + etbId, { method: "PUT", silent: true, body: {} });
            } catch (err4) {
                if (err4 && err4.status !== 404) throw err4;
                await Api.request("/environnements/etablissements-proximite/", { method: "POST", body: { recensement_id: recensementId, type_etablissement_id: etbId } });
            }
        }

        for (i = 0; i < existingEcoulements.length; i += 1) {
            if ((section.ecoulementTypeIds || []).indexOf(existingEcoulements[i].type_ecoulement_id) === -1) {
                await Api.request("/environnements/ecoulements-produits/" + recensementId + "/" + existingEcoulements[i].type_ecoulement_id, { method: "DELETE" });
            }
        }

        for (i = 0; i < existingMarches.length; i += 1) {
            if ((section.marcheTypeIds || []).indexOf(existingMarches[i].type_marche_id) === -1) {
                await Api.request("/environnements/marches-produits/" + recensementId + "/" + existingMarches[i].type_marche_id, { method: "DELETE" });
            }
        }

        for (i = 0; i < existingOrganisations.length; i += 1) {
            if ((section.organisationTypeIds || []).indexOf(existingOrganisations[i].type_organisation_id) === -1) {
                await Api.request("/environnements/organisations-agricoles/" + recensementId + "/" + existingOrganisations[i].type_organisation_id, { method: "DELETE" });
            }
        }

        for (i = 0; i < existingEtablissements.length; i += 1) {
            if ((section.etablissementTypeIds || []).indexOf(existingEtablissements[i].type_etablissement_id) === -1) {
                await Api.request("/environnements/etablissements-proximite/" + recensementId + "/" + existingEtablissements[i].type_etablissement_id, { method: "DELETE" });
            }
        }
    }

    async function loadExisting(state, recensementId) {
        await ensureRefs(state);
        var rows = await Promise.all([
            Api.request("/environnements/ecoulements-produits/?recensement_id=" + recensementId),
            Api.request("/environnements/marches-produits/?recensement_id=" + recensementId),
            Api.request("/environnements/organisations-agricoles/?recensement_id=" + recensementId),
            Api.request("/environnements/etablissements-proximite/?recensement_id=" + recensementId)
        ]);

        state.dossier.sections.environnement.ecoulementTypeIds = (Array.isArray(rows[0]) ? rows[0] : []).map(function (x) { return x.type_ecoulement_id; });
        state.dossier.sections.environnement.marcheTypeIds = (Array.isArray(rows[1]) ? rows[1] : []).map(function (x) { return x.type_marche_id; });
        state.dossier.sections.environnement.organisationTypeIds = (Array.isArray(rows[2]) ? rows[2] : []).map(function (x) { return x.type_organisation_id; });
        state.dossier.sections.environnement.etablissementTypeIds = (Array.isArray(rows[3]) ? rows[3] : []).map(function (x) { return x.type_etablissement_id; });
    }

    function evaluate(state) {
        var section = state.dossier.sections.environnement;
        var count = (section.ecoulementTypeIds || []).length + (section.marcheTypeIds || []).length + (section.organisationTypeIds || []).length + (section.etablissementTypeIds || []).length;
        if (!count) return "empty";
        return "completed";
    }

    window.WizardSections = window.WizardSections || {};
    window.WizardSections.environnement = {
        render: render,
        bind: bind,
        collect: collect,
        persist: persist,
        loadExisting: loadExisting,
        evaluate: evaluate
    };
})();
