(function () {
    var SYMBOLS = {
        completed: "\u2713",
        partial: "\u26a0",
        empty: "\u25cb",
        active: "\u270e"
    };

    function esc(value) {
        return String(value == null ? "" : value)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/\"/g, "&quot;");
    }

    function getHashParams() {
        var rawHash = window.location.hash.replace("#", "");
        return new URLSearchParams(rawHash.split("?").slice(1).join("?"));
    }

    function byId(id) {
        return document.getElementById(id);
    }

    function nowIsoDate() {
        return new Date().toISOString().slice(0, 10);
    }

    function wt(key, fallback) {
        if (window.I18n && typeof window.I18n.t === "function") {
            var translated = window.I18n.t(key);
            if (translated && translated !== key) {
                return translated;
            }
        }
        return fallback || key;
    }

    function currentLang() {
        if (window.I18n && typeof window.I18n.getLanguage === "function") {
            return window.I18n.getLanguage();
        }
        return "fr";
    }

    function draftKey() {
        var cid = state.dossier.campagne_id || state.context.campagne_id || "0";
        var rid = state.recordId || state.context.recensement_id || "new";
        return "wizard_draft_" + cid + "_" + rid;
    }

    var state = {
        initialized: false,
        currentIndex: 0,
        autoSaveTimer: null,
        dirty: false,
        loading: false,
        recordId: null,
        context: {
            campagne_id: null,
            exploitation_id: null,
            recensement_id: null
        },
        campaigns: [],
        statuses: [],
        exploitations: [],
        wilayas: [],
        communes: [],
        dossier: {
            campagne_id: null,
            exploitation_id: null,
            date_recensement: null,
            status_id: null,
            sections: {
                identification: {},
                superficies: {},
                cultures: {},
                elevage: {},
                equipements: {},
                eau: {},
                financement: {},
                assurances: {},
                environnement: {},
                validation: {}
            }
        },
        sections: [
            { key: "identification", labelKey: "wizard_section_identification", label: "Identification exploitation" },
            { key: "superficies", labelKey: "wizard_section_superficies", label: "Superficie" },
            { key: "cultures", labelKey: "wizard_section_cultures", label: "Cultures" },
            { key: "elevage", labelKey: "wizard_section_elevage", label: "Elevage" },
            { key: "equipements", labelKey: "wizard_section_equipements", label: "Equipements" },
            { key: "eau", labelKey: "wizard_section_eau", label: "Eau" },
            { key: "financement", labelKey: "wizard_section_financement", label: "Financement" },
            { key: "assurances", labelKey: "wizard_section_assurances", label: "Assurances" },
            { key: "environnement", labelKey: "wizard_section_environnement", label: "Commercialisation et organisations" },
            { key: "validation", labelKey: "wizard_section_validation", label: "Validation" }
        ]
    };

    function parseContext() {
        var params = getHashParams();
        var campagne = parseInt(params.get("campagne_id"), 10);
        var exploitation = parseInt(params.get("exploitation_id"), 10);
        var recensement = parseInt(params.get("recensement_id"), 10);
        state.context.campagne_id = Number.isFinite(campagne) ? campagne : null;
        state.context.exploitation_id = Number.isFinite(exploitation) ? exploitation : null;
        state.context.recensement_id = Number.isFinite(recensement) ? recensement : null;
        state.recordId = state.context.recensement_id;
    }

    function showToast(message, type) {
        if (window.UI && typeof window.UI.showToast === "function") {
            window.UI.showToast(message, type || "info");
        }
    }

    function persistLocalDraft() {
        try {
            localStorage.setItem(draftKey(), JSON.stringify({
                saved_at: new Date().toISOString(),
                record_id: state.recordId,
                dossier: state.dossier
            }));
        } catch (err) {
            console.warn("Unable to persist local draft", err);
        }
    }

    function hydrateFromLocalDraft() {
        try {
            var raw = localStorage.getItem(draftKey());
            if (!raw) {
                return;
            }
            var parsed = JSON.parse(raw);
            if (!parsed || !parsed.dossier) {
                return;
            }
            state.dossier = Object.assign({}, state.dossier, parsed.dossier);
            if (parsed.record_id && !state.recordId) {
                state.recordId = parsed.record_id;
            }
            var indicator = byId("autosave-status");
            if (indicator) {
                indicator.textContent = wt("wizard_autosave_local_loaded", "Brouillon local charge");
            }
        } catch (err) {
            console.warn("Unable to load local draft", err);
        }
    }

    async function loadExistingRecensement() {
        if (!state.context.recensement_id) {
            return;
        }
        var recensement = await Api.getRecensement(state.context.recensement_id);
        if (!recensement || !recensement.id) {
            return;
        }

        state.recordId = recensement.id;
        state.dossier.campagne_id = recensement.campagne_id || state.dossier.campagne_id;
        state.dossier.exploitation_id = recensement.exploitation_id || state.dossier.exploitation_id;
        state.dossier.date_recensement = recensement.date_recensement
            ? String(recensement.date_recensement).slice(0, 10)
            : (state.dossier.date_recensement || nowIsoDate());
        state.dossier.status_id = recensement.status_id || state.dossier.status_id;
        state.dossier.sections.identification = {
            exploitation_id: state.dossier.exploitation_id,
            date_recensement: state.dossier.date_recensement
        };
    }

    async function bootstrapReferences() {
        var responses = await Promise.all([
            Api.getCampagnes(),
            Api.getRecensementStatuses(),
            Api.getWilayas(),
            Api.getCommunes(null, 0, 2000)
        ]);

        state.campaigns = Array.isArray(responses[0]) ? responses[0] : [];
        state.statuses = Array.isArray(responses[1]) ? responses[1] : [];
        state.wilayas = Array.isArray(responses[2]) ? responses[2] : [];
        state.communes = Array.isArray(responses[3]) ? responses[3] : [];

        if (state.context.campagne_id) {
            state.dossier.campagne_id = state.context.campagne_id;
        }
        if (state.context.exploitation_id) {
            state.dossier.exploitation_id = state.context.exploitation_id;
        }
        if (!state.dossier.date_recensement) {
            state.dossier.date_recensement = nowIsoDate();
        }
    }

    function currentCampaign() {
        return state.campaigns.find(function (item) {
            return item.id === state.dossier.campagne_id;
        }) || null;
    }

    function resolveStatusId(preferred) {
        var names = preferred.map(function (item) { return item.toLowerCase(); });
        var match = state.statuses.find(function (status) {
            var fr = String(status.nom_fr || "").toLowerCase();
            var ar = String(status.nom_ar || "").toLowerCase();
            return names.some(function (name) {
                return fr.indexOf(name) !== -1 || ar.indexOf(name) !== -1;
            });
        });
        return match ? match.id : null;
    }

    function updateBreadcrumb() {
        var campaign = currentCampaign();
        var lang = currentLang();
        var campaignName = lang === "ar"
            ? (campaign && campaign.nom_ar ? campaign.nom_ar : (campaign && campaign.nom_fr ? campaign.nom_fr : null))
            : (campaign && campaign.nom_fr ? campaign.nom_fr : (campaign && campaign.nom_ar ? campaign.nom_ar : null));
        var campaignLabel = campaignName || (wt("campaign", "Campagne") + (campaign && campaign.id ? (" " + campaign.id) : ""));
        var dossierPrefix = wt("dossier_detail", "Dossier");
        var dossierLabel = state.recordId ? (dossierPrefix + " #" + state.recordId) : wt("wizard_new_dossier", "Nouveau dossier");
        var sep = " > ";
        var el = byId("wizard-breadcrumb");
        if (el) {
            el.textContent = campaignLabel + sep + wt("recensements", "Recensements") + sep + dossierLabel;
        }
    }

    function evaluateSection(sectionKey) {
        var module = window.WizardSections && window.WizardSections[sectionKey];
        if (!module || typeof module.evaluate !== "function") {
            return "empty";
        }
        return module.evaluate(state);
    }

    function renderSectionStatusList() {
        var list = byId("wizard-section-status");
        if (!list) return;
        list.innerHTML = state.sections.map(function (section, idx) {
            var status = idx === state.currentIndex ? "active" : evaluateSection(section.key);
            var symbol = SYMBOLS[status] || SYMBOLS.empty;
            var label = wt(section.labelKey, section.label);
            return ""
                + "<button type=\"button\" class=\"wizard-status-item wizard-status-" + status + "\""
                + " onclick=\"CensusWizardCore.goTo(" + idx + ")\">"
                + "<span class=\"wizard-status-symbol\">" + symbol + "</span>"
                + "<span>" + esc(label) + "</span>"
                + "</button>";
        }).join("");
    }

    function renderStepContainer() {
        var title = byId("wizard-step-title");
        var body = byId("wizard-step-body");
        if (!title || !body) return;

        var section = state.sections[state.currentIndex];
        var module = window.WizardSections && window.WizardSections[section.key];
        title.textContent = wt(section.labelKey, section.label);

        if (!module || typeof module.render !== "function") {
            body.innerHTML = "<div class=\"table-state-cell\">" + esc(wt("wizard_module_unavailable", "Module indisponible")) + "</div>";
            return;
        }

        try {
            body.innerHTML = module.render(state);
            if (typeof module.bind === "function") {
                module.bind(state, markDirty);
            }
        } catch (err) {
            console.error("Wizard section render error", section.key, err);
            body.innerHTML = "<div class=\"table-state-cell\">" + esc(wt("wizard_section_load_error", "Erreur de chargement de la section")) + "</div>";
        }

        updateNavButtons();
        renderSectionStatusList();
        renderProgress();
        updateBreadcrumb();
    }

    function updateNavButtons() {
        var prev = byId("btn-prev");
        var next = byId("btn-next");
        var submit = byId("btn-submit");
        var isLast = state.currentIndex === state.sections.length - 1;
        if (prev) prev.style.display = state.currentIndex > 0 ? "" : "none";
        if (next) {
            next.textContent = wt("pagination_next", "Suivant");
            next.style.display = isLast ? "none" : "";
        }
        if (submit) {
            submit.textContent = wt("wizard_submit", "Soumettre");
            submit.disabled = !isLast;
        }
    }

    function requiredSectionKeys() {
        return [
            "identification",
            "superficies",
            "cultures",
            "elevage",
            "equipements",
            "eau",
            "financement",
            "assurances",
            "environnement"
        ];
    }

    function getEmptyRequiredSections() {
        return requiredSectionKeys().filter(function (sectionKey) {
            return evaluateSection(sectionKey) === "empty";
        });
    }

    function renderProgress() {
        var ratio = (state.currentIndex + 1) / state.sections.length;
        var bar = byId("wizard-progress-bar");
        var counter = byId("wizard-step-counter");
        if (bar) bar.style.width = Math.round(ratio * 100) + "%";
        if (counter) {
            counter.textContent = wt("wizard_step", "Etape") + " " + (state.currentIndex + 1) + " / " + state.sections.length;
        }
    }

    function markDirty() {
        state.dirty = true;
        var indicator = byId("autosave-status");
        if (indicator) {
            indicator.textContent = wt("wizard_autosave_saving", "Enregistrement...");
        }
    }

    function collectCurrentSection() {
        var section = state.sections[state.currentIndex];
        var module = window.WizardSections && window.WizardSections[section.key];
        if (!module || typeof module.collect !== "function") {
            return;
        }
        try {
            module.collect(state);
        } catch (err) {
            console.error("Wizard section collect error", section.key, err);
            throw err;
        }
    }

    async function hydrateSectionsFromApi() {
        if (!state.recordId) {
            return;
        }
        for (var i = 0; i < state.sections.length; i += 1) {
            var section = state.sections[i];
            var module = window.WizardSections && window.WizardSections[section.key];
            if (!module || typeof module.loadExisting !== "function") {
                continue;
            }
            try {
                await module.loadExisting(state, state.recordId);
            } catch (err) {
                console.error("Failed to hydrate section", section.key, err);
            }
        }
    }

    async function persistSections() {
        var failures = [];
        if (!state.recordId) {
            return failures;
        }
        for (var i = 0; i < state.sections.length; i += 1) {
            var section = state.sections[i];
            var module = window.WizardSections && window.WizardSections[section.key];
            if (!module || typeof module.persist !== "function") {
                continue;
            }
            try {
                await module.persist(state, state.recordId);
            } catch (err) {
                console.error("Failed to persist section", section.key, err);
                failures.push({ key: section.key, error: err });
            }
        }
        return failures;
    }

    async function saveDraft(silent) {
        collectCurrentSection();

        if (!state.dossier.campagne_id || !state.dossier.exploitation_id) {
            return;
        }

        var draftStatusId = 1;
        var payload = {
            campagne_id: state.dossier.campagne_id,
            exploitation_id: state.dossier.exploitation_id,
            date_recensement: state.dossier.date_recensement || nowIsoDate(),
            status_id: draftStatusId
        };

        if (!state.recordId) {
            var created = await Api.createRecensement(payload);
            state.recordId = created && created.id ? created.id : null;
        } else {
            await Api.updateRecensement(state.recordId, payload);
        }

        var failures = await persistSections();

        persistLocalDraft();
        state.dirty = false;
        var indicator = byId("autosave-status");
        if (indicator) {
            indicator.textContent = failures.length
                ? ("\u26a0 " + wt("wizard_autosave_partial", "Sauvegarde partielle"))
                : ("\u2713 " + wt("wizard_autosave_done", "Sauvegarde effectuee"));
        }

        if (failures.length) {
            showToast(wt("wizard_sync_partial_warning", "Certaines sections n'ont pas pu etre synchronisees"), "warning");
        } else if (!silent) {
            showToast(wt("wizard_draft_saved", "Brouillon enregistre"), "success");
        }
        updateBreadcrumb();
    }

    async function submitDossier() {
        collectCurrentSection();

        if (!state.dossier.campagne_id || !state.dossier.exploitation_id) {
            showToast(wt("wizard_required_campaign_exploitation", "Campagne et exploitation obligatoires"), "warning");
            return;
        }

        var emptySections = getEmptyRequiredSections();
        if (emptySections.length) {
            var firstSectionKey = emptySections[0];
            var firstIndex = state.sections.findIndex(function (section) {
                return section.key === firstSectionKey;
            });
            if (firstIndex >= 0) {
                goTo(firstIndex);
            }
            showToast(
                wt(
                    "wizard_required_sections_missing",
                    "Certaines sections obligatoires sont vides. Completez-les avant la soumission."
                ),
                "warning"
            );
            return;
        }

        var submitStatusId = resolveStatusId(["recense", "recensee", "soumis", "valide"]) || resolveStatusId(["en cours"]);
        var payload = {
            campagne_id: state.dossier.campagne_id,
            exploitation_id: state.dossier.exploitation_id,
            date_recensement: state.dossier.date_recensement || nowIsoDate(),
            status_id: submitStatusId
        };

        if (!state.recordId) {
            var created = await Api.createRecensement(payload);
            state.recordId = created && created.id ? created.id : null;
        } else {
            await Api.updateRecensement(state.recordId, payload);
        }

        var failures = await persistSections();
        if (failures.length) {
            throw new Error(wt(
                "wizard_submit_partial_error",
                "Certaines sections n'ont pas pu etre enregistrees. Corrigez les erreurs puis recommencez."
            ));
        }

        try {
            localStorage.removeItem(draftKey());
        } catch (err) {
            console.warn("Unable to clear local draft", err);
        }
        state.dirty = false;
        showToast(wt("wizard_submitted", "Dossier soumis"), "success");
        window.location.hash = "recensements?campagne_id=" + state.dossier.campagne_id;
    }

    function startAutosave() {
        stopAutosave();
        state.autoSaveTimer = setInterval(function () {
            if (state.loading || !state.dirty) {
                return;
            }
            saveDraft(true).catch(function (err) {
                console.error("Autosave failed", err);
            });
        }, 30000);
    }

    function stopAutosave() {
        if (state.autoSaveTimer) {
            clearInterval(state.autoSaveTimer);
            state.autoSaveTimer = null;
        }
    }

    async function init() {
        if (state.initialized) {
            refreshLanguage();
            return;
        }
        state.loading = true;
        parseContext();

        try {
            await bootstrapReferences();
            await loadExistingRecensement();
            hydrateFromLocalDraft();
            await hydrateSectionsFromApi();
            if (!state.dossier.campagne_id) {
                showToast(wt("wizard_select_campaign_before_start", "Selectionnez une campagne active avant de lancer le wizard"), "warning");
                window.location.hash = "campaigns-manager";
                return;
            }

            renderStepContainer();
            renderSectionStatusList();
            renderProgress();
            var indicator = byId("autosave-status");
            if (indicator) {
                indicator.textContent = wt("wizard_autosave_none", "Aucune modification");
            }
            startAutosave();
            state.initialized = true;
        } catch (error) {
            console.error("Wizard init error", error);
            showToast(error.message || wt("wizard_load_error", "Erreur de chargement du wizard"), "error");
        } finally {
            state.loading = false;
        }
    }

    function goTo(index) {
        if (index < 0 || index >= state.sections.length) return;
        collectCurrentSection();
        state.currentIndex = index;
        renderStepContainer();
    }

    function next() {
        if (state.currentIndex === 0) {
            collectCurrentSection();
            if (!state.dossier.exploitation_id) {
                showToast(wt("wizard_select_exploitation_continue", "Selectionnez une exploitation pour continuer"), "warning");
                return;
            }
        }
        goTo(state.currentIndex + 1);
    }

    function submit() {
        if (state.currentIndex !== state.sections.length - 1) {
            goTo(state.sections.length - 1);
            showToast(wt("wizard_go_validation_before_submit", "Accedez a l'etape Validation avant la soumission"), "info");
            return;
        }
        if (!confirm(wt("wizard_submit_confirm", "Confirmer la soumission du dossier ?"))) return;
        var btnSubmit = document.getElementById('btn-submit');
        if (btnSubmit) { btnSubmit.disabled = true; btnSubmit.style.opacity = '0.6'; }
        submitDossier().catch(function (err) {
            showToast(err.message || wt("wizard_submit_error", "Erreur de soumission"), "error");
        }).finally(function () {
            if (btnSubmit) { btnSubmit.disabled = false; btnSubmit.style.opacity = ''; }
        });
    }

    function prev() {
        if (state.currentIndex > 0) {
            goTo(state.currentIndex - 1);
        }
    }

    function close() {
        stopAutosave();
        if (state.dossier.campagne_id) {
            window.location.hash = "recensements?campagne_id=" + state.dossier.campagne_id;
        } else {
            window.location.hash = "campaigns-manager";
        }
    }

    function refreshLanguage() {
        renderStepContainer();
        renderSectionStatusList();
        renderProgress();
        updateBreadcrumb();
        var indicator = byId("autosave-status");
        if (indicator && !state.dirty) {
            indicator.textContent = wt("wizard_autosave_none", "Aucune modification");
        }
    }

    window.CensusWizardCore = {
        state: state,
        init: init,
        goTo: goTo,
        next: next,
        submit: submit,
        prev: prev,
        close: close,
        quit: close,  // Alias for UI button
        refreshLanguage: refreshLanguage,
        saveDraft: function () {
            var btnDraft = document.querySelector('[data-i18n="wizard_save_draft"]');
            if (!confirm(wt("wizard_draft_confirm", "Enregistrer le brouillon ?"))) return;
            if (btnDraft) { btnDraft.disabled = true; btnDraft.style.opacity = '0.6'; }
            saveDraft(false).catch(function (err) {
                showToast(err.message || wt("wizard_save_draft_error", "Erreur enregistrement brouillon"), "error");
            }).finally(function () {
                if (btnDraft) { btnDraft.disabled = false; btnDraft.style.opacity = ''; }
            });
        },
        markDirty: markDirty,
        renderSectionStatusList: renderSectionStatusList,
        updateBreadcrumb: updateBreadcrumb
    };
})();