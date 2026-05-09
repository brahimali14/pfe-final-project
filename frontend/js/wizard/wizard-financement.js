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
        var section = state.dossier.sections.financement;
        if (!section.typeFinancements) {
            var typeFinancements = await Api.request("/type_financements/");
            section.typeFinancements = Array.isArray(typeFinancements) ? typeFinancements : [];
        }
        if (!section.typeCredits) {
            var typeCredits = await Api.request("/type_credit_bancaires/");
            section.typeCredits = Array.isArray(typeCredits) ? typeCredits : [];
        }
        if (!section.typeSoutiens) {
            var typeSoutiens = await Api.request("/type_soutien_publics/");
            section.typeSoutiens = Array.isArray(typeSoutiens) ? typeSoutiens : [];
        }
        if (!Array.isArray(section.financementTypeIds)) section.financementTypeIds = [];
        if (!Array.isArray(section.creditTypeIds)) section.creditTypeIds = [];
        if (!Array.isArray(section.soutienTypeIds)) section.soutienTypeIds = [];
    }

    function checkBlock(list, idPrefix, key) {
        return "<div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px;'>" + list.map(function (item) {
            return "<label style='display:flex;gap:8px;align-items:center;'><input class='" + idPrefix + "' data-id='" + item.id + "' type='checkbox' " + (key.indexOf(item.id) !== -1 ? "checked" : "") + ">" + esc(item.nom_fr || item.nom_ar || item.id) + "</label>";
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
        var section = state.dossier.sections.financement;
        if (!(section.typeFinancements || []).length) {
            return "<div class='table-state-cell'>" + t("wizard_loading_financement_refs") + "</div>";
        }

        return ""
            + "<h4 style='margin:0 0 8px;'>" + t("wizard_financing") + "</h4>"
            + checkBlock(section.typeFinancements || [], "wiz-fin", section.financementTypeIds || [])
            + "<h4 style='margin:12px 0 8px;'>" + t("wizard_bank_credit") + "</h4>"
            + checkBlock(section.typeCredits || [], "wiz-cred", section.creditTypeIds || [])
            + "<h4 style='margin:12px 0 8px;'>" + t("wizard_public_support") + "</h4>"
            + checkBlock(section.typeSoutiens || [], "wiz-sout", section.soutienTypeIds || []);
    }

    function bind(state, markDirty) {
        var section = state.dossier.sections.financement || {};
        var needsRefresh = !((section.typeFinancements || []).length) || !((section.typeCredits || []).length) || !((section.typeSoutiens || []).length);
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
        var section = state.dossier.sections.financement;
        section.financementTypeIds = collectChecked(".wiz-fin");
        section.creditTypeIds = collectChecked(".wiz-cred");
        section.soutienTypeIds = collectChecked(".wiz-sout");
    }

    async function persist(state, recensementId) {
        var section = state.dossier.sections.financement;
        var i;
        var rows = await Promise.all([
            Api.request("/financements/?recensement_id=" + recensementId),
            Api.request("/credit-bancaire/?recensement_id=" + recensementId),
            Api.request("/soutien-public/?recensement_id=" + recensementId)
        ]);
        var existingFinancements = (Array.isArray(rows[0]) ? rows[0] : []);
        var existingCredits = (Array.isArray(rows[1]) ? rows[1] : []);
        var existingSoutiens = (Array.isArray(rows[2]) ? rows[2] : []);

        for (i = 0; i < (section.financementTypeIds || []).length; i += 1) {
            var finId = section.financementTypeIds[i];
            try {
                await Api.request("/financements/" + recensementId + "/" + finId, { method: "PUT", silent: true, body: {} });
            } catch (err) {
                if (err && err.status !== 404) throw err;
                await Api.request("/financements/", { method: "POST", body: { recensement_id: recensementId, type_financement_id: finId } });
            }
        }

        for (i = 0; i < (section.creditTypeIds || []).length; i += 1) {
            var credId = section.creditTypeIds[i];
            try {
                await Api.request("/credit-bancaire/" + recensementId + "/" + credId, { method: "PUT", silent: true, body: {} });
            } catch (err2) {
                if (err2 && err2.status !== 404) throw err2;
                await Api.request("/credit-bancaire/", { method: "POST", body: { recensement_id: recensementId, type_credit_id: credId } });
            }
        }

        for (i = 0; i < (section.soutienTypeIds || []).length; i += 1) {
            var soutId = section.soutienTypeIds[i];
            try {
                await Api.request("/soutien-public/" + recensementId + "/" + soutId, { method: "PUT", silent: true, body: {} });
            } catch (err3) {
                if (err3 && err3.status !== 404) throw err3;
                await Api.request("/soutien-public/", { method: "POST", body: { recensement_id: recensementId, type_soutien_id: soutId } });
            }
        }

        for (i = 0; i < existingFinancements.length; i += 1) {
            if ((section.financementTypeIds || []).indexOf(existingFinancements[i].type_financement_id) === -1) {
                await Api.request("/financements/" + recensementId + "/" + existingFinancements[i].type_financement_id, { method: "DELETE" });
            }
        }

        for (i = 0; i < existingCredits.length; i += 1) {
            if ((section.creditTypeIds || []).indexOf(existingCredits[i].type_credit_id) === -1) {
                await Api.request("/credit-bancaire/" + recensementId + "/" + existingCredits[i].type_credit_id, { method: "DELETE" });
            }
        }

        for (i = 0; i < existingSoutiens.length; i += 1) {
            if ((section.soutienTypeIds || []).indexOf(existingSoutiens[i].type_soutien_id) === -1) {
                await Api.request("/soutien-public/" + recensementId + "/" + existingSoutiens[i].type_soutien_id, { method: "DELETE" });
            }
        }
    }

    async function loadExisting(state, recensementId) {
        await ensureRefs(state);
        var rows = await Promise.all([
            Api.request("/financements/?recensement_id=" + recensementId),
            Api.request("/credit-bancaire/?recensement_id=" + recensementId),
            Api.request("/soutien-public/?recensement_id=" + recensementId)
        ]);

        state.dossier.sections.financement.financementTypeIds = (Array.isArray(rows[0]) ? rows[0] : []).map(function (x) { return x.type_financement_id; });

        state.dossier.sections.financement.creditTypeIds = (Array.isArray(rows[1]) ? rows[1] : []).map(function (x) { return x.type_credit_id; });

        state.dossier.sections.financement.soutienTypeIds = (Array.isArray(rows[2]) ? rows[2] : []).map(function (x) { return x.type_soutien_id; });
    }

    function evaluate(state) {
        var section = state.dossier.sections.financement;
        var count = (section.financementTypeIds || []).length + (section.creditTypeIds || []).length + (section.soutienTypeIds || []).length;
        if (!count) return "empty";
        return "completed";
    }

    window.WizardSections = window.WizardSections || {};
    window.WizardSections.financement = {
        render: render,
        bind: bind,
        collect: collect,
        persist: persist,
        loadExisting: loadExisting,
        evaluate: evaluate
    };
})();