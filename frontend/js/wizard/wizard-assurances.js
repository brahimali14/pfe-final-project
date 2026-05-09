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
        var section = state.dossier.sections.assurances;
        if (!section.typeAssurances) {
            var refs = await Api.request("/type_assurances_agricoles/");
            section.typeAssurances = Array.isArray(refs) ? refs : [];
        }
        if (!Array.isArray(section.typeAssuranceIds)) section.typeAssuranceIds = [];
    }

    function render(state) {
        var section = state.dossier.sections.assurances;
        var refs = section.typeAssurances || [];
        if (!refs.length) {
            return "<div class='table-state-cell'>" + t("wizard_loading_assurance_types") + "</div>";
        }

        return ""
            + "<h4 style='margin:0 0 8px;'>" + t("wizard_agricultural_assurances") + "</h4>"
            + "<div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px;'>"
            + refs.map(function (item) {
                return "<label style='display:flex;gap:8px;align-items:center;'><input class='wiz-assurance-type' data-id='" + item.id + "' type='checkbox' " + (section.typeAssuranceIds.indexOf(item.id) !== -1 ? "checked" : "") + ">" + esc(item.nom_fr || item.nom_ar || item.id) + "</label>";
            }).join("")
            + "</div>";
    }

    function bind(state, markDirty) {
        var section = state.dossier.sections.assurances || {};
        var needsRefresh = !((section.typeAssurances || []).length);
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
        var ids = [];
        document.querySelectorAll(".wiz-assurance-type").forEach(function (input) {
            if (input.checked) ids.push(parseInt(input.getAttribute("data-id"), 10));
        });
        state.dossier.sections.assurances.typeAssuranceIds = ids.filter(function (id) { return Number.isFinite(id); });
    }

    async function persist(state, recensementId) {
        var ids = state.dossier.sections.assurances.typeAssuranceIds || [];
        var rows = await Api.request("/assurances-agricoles/?recensement_id=" + recensementId);
        var existing = (Array.isArray(rows) ? rows : []);
        for (var i = 0; i < ids.length; i += 1) {
            var typeId = ids[i];
            try {
                await Api.request("/assurances-agricoles/" + recensementId + "/" + typeId, { method: "PUT", silent: true, body: {} });
            } catch (err) {
                if (err && err.status !== 404) throw err;
                await Api.request("/assurances-agricoles/", {
                    method: "POST",
                    body: {
                        recensement_id: recensementId,
                        type_assurance_id: typeId
                    }
                });
            }
        }

        for (var j = 0; j < existing.length; j += 1) {
            if (ids.indexOf(existing[j].type_assurance_id) === -1) {
                await Api.request("/assurances-agricoles/" + recensementId + "/" + existing[j].type_assurance_id, { method: "DELETE" });
            }
        }
    }

    async function loadExisting(state, recensementId) {
        await ensureRefs(state);
        var rows = await Api.request("/assurances-agricoles/?recensement_id=" + recensementId);
        state.dossier.sections.assurances.typeAssuranceIds = (Array.isArray(rows) ? rows : []).map(function (x) {
            return x.type_assurance_id;
        });
    }

    function evaluate(state) {
        var ids = state.dossier.sections.assurances.typeAssuranceIds || [];
        return ids.length ? "completed" : "empty";
    }

    window.WizardSections = window.WizardSections || {};
    window.WizardSections.assurances = {
        render: render,
        bind: bind,
        collect: collect,
        persist: persist,
        loadExisting: loadExisting,
        evaluate: evaluate
    };
})();