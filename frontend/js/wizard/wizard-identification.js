(function () {
    function esc(value) {
        return String(value == null ? "" : value)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/\"/g, "&quot;");
    }

    function t(key) {
        return (window.I18n && typeof window.I18n.t === "function") ? window.I18n.t(key) : key;
    }

    function isAr() {
        return window.I18n && typeof window.I18n.getLanguage === "function" && window.I18n.getLanguage() === "ar";
    }

    function refLabel(item, fallback) {
        if (!item) return fallback || "";
        return isAr()
            ? (item.nom_ar || item.nom_fr || fallback || item.id)
            : (item.nom_fr || item.nom_ar || fallback || item.id);
    }

    function render(state) {
        var campaign = state.campaigns.find(function (item) { return item.id === state.dossier.campagne_id; });
        var campaignLabel = campaign ? refLabel(campaign, t("wizard_campaign_label") + " " + campaign.id) : t("wizard_campaign_label");

        // If a campaign is already selected (from URL param or existing recensement), show a read-only input.
        // Otherwise show a select dropdown so agents can pick an active campaign.
        var hasCampaign = !!state.dossier.campagne_id;
        var campaignField;
        if (hasCampaign) {
            campaignField = "  <input class=\"app-input\" type=\"text\" value=\"" + esc(campaignLabel) + "\" disabled>";
        } else {
            var campaignOptions = "<option value=''>" + esc(t("select_campaign") || "-- Sélectionner une campagne --") + "</option>"
                + state.campaigns.map(function (c) {
                    return "<option value='" + c.id + "' "
                        + (c.statut === "clotured" ? "class='opt-clotured'" : "")
                        + ">" + esc(refLabel(c, "Campagne " + c.id))
                        + (c.statut === "active" ? " ✓" : (c.statut === "clotured" ? " (clôturée)" : " (préparation)"))
                        + "</option>";
                }).join("");
            campaignField = "  <select id=\"wiz-campagne\" class=\"app-input app-select\" required>" + campaignOptions + "</select>";
        }

        return ""
            + "<div class=\"form-field\">"
            + "  <label>" + esc(t("wizard_campaign_label")) + "</label>"
            + campaignField
            + "</div>"
            + "<div class=\"wizard-filters-grid\">"
            + "  <div class=\"form-field\"><label data-i18n=\"wilaya\">Wilaya</label><select id=\"wiz-wilaya\" class=\"app-input app-select\"></select></div>"
            + "  <div class=\"form-field\"><label data-i18n=\"commune\">Commune</label><select id=\"wiz-commune\" class=\"app-input app-select\"></select></div>"
            + "  <div class=\"form-field\"><label data-i18n=\"exploitant_name\">Nom exploitant</label><input id=\"wiz-exploitant-name\" class=\"app-input\" type=\"text\" data-i18n-placeholder=\"search\"></div>"
            + "  <div class=\"form-field\"><label data-i18n=\"exploitation_name\">Nom exploitation</label><input id=\"wiz-exploitation-name\" class=\"app-input\" type=\"text\" data-i18n-placeholder=\"search\"></div>"
            + "  <div class=\"form-field\"><label data-i18n=\"exploitation_id\">ID exploitation</label><input id=\"wiz-exploitation-id\" class=\"app-input\" type=\"number\" min=\"1\" data-i18n-placeholder=\"search\"></div>"
            + "  <div class=\"form-field\" style=\"display:flex;align-items:flex-end;\"><button id=\"wiz-refresh-exploitations\" type=\"button\" class=\"app-btn app-btn-muted\" data-i18n=\"filter\">Filtrer</button></div>"
            + "</div>"
            + "<div class=\"form-field\">"
            + "  <label data-i18n=\"exploitation_not_yet_recorded\">Exploitation non recensee *</label>"
            + "  <select id=\"wiz-exploitation\" class=\"app-input app-select\" required></select>"
            + "</div>"
            + "<div class=\"form-field\">"
            + "  <label>" + esc(t("recensement_date")) + "</label>"
            + "  <input id=\"wiz-date-recensement\" class=\"app-input\" type=\"date\">"
            + "</div>"
            + "<div id=\"wiz-exploitation-info\" class=\"info-box\" style=\"display:none;\"></div>";
    }

    function fillWilayaSelect(state) {
        var select = document.getElementById("wiz-wilaya");
        if (!select) return;
        select.innerHTML = "<option value=''>" + esc(t("all_wilayas")) + "</option>" + state.wilayas.map(function (w) {
            return "<option value='" + w.id + "'>" + esc(refLabel(w, w.id)) + "</option>";
        }).join("");
    }

    function fillCommuneSelect(state) {
        var select = document.getElementById("wiz-commune");
        if (!select) return;
        var wilayaSelect = document.getElementById("wiz-wilaya");
        var wilayaId = wilayaSelect ? parseInt(wilayaSelect.value, 10) : NaN;
        var source = Array.isArray(state.wizardCommunes) ? state.wizardCommunes : state.communes;
        var rows = source.filter(function (c) {
            return !Number.isFinite(wilayaId) || c.wilaya_id === wilayaId;
        });
        select.innerHTML = "<option value=''>" + esc(t("all_communes")) + "</option>" + rows.map(function (c) {
            return "<option value='" + c.id + "'>" + esc(refLabel(c, c.id)) + "</option>";
        }).join("");
    }

    function fillExploitationSelect(state) {
        var select = document.getElementById("wiz-exploitation");
        if (!select) return;

        var options = state.exploitations.map(function (e) {
            var label = isAr()
                ? (e.nom_exploitation_ar || e.nom_exploitation_fr || (t("wizard_exploitation_label") + " #" + e.id))
                : (e.nom_exploitation_fr || e.nom_exploitation_ar || (t("wizard_exploitation_label") + " #" + e.id));
            return "<option value='" + e.id + "'>" + esc(label + " (ID " + e.id + ")") + "</option>";
        }).join("");

        if (!state.exploitations.length) {
            select.innerHTML = "<option value=''>" + esc(t("wizard_no_exploitation_available")) + "</option>";
            return;
        }

        select.innerHTML = "<option value=''>" + esc(t("select_exploitation")) + "</option>" + options;

        if (state.dossier.exploitation_id) {
            select.value = String(state.dossier.exploitation_id);
        }
    }

    async function refreshCommunesForSelectedWilaya(state) {
        var wilayaSelect = document.getElementById("wiz-wilaya");
        if (!wilayaSelect) return;

        var wilayaId = parseInt(wilayaSelect.value, 10);
        if (!Number.isFinite(wilayaId)) {
            state.wizardCommunes = state.communes;
            fillCommuneSelect(state);
            return;
        }

        try {
            var communes = await Api.getCommunes(wilayaId);
            state.wizardCommunes = Array.isArray(communes) ? communes : [];
        } catch (err) {
            console.error("Failed loading communes by wilaya", err);
            state.wizardCommunes = [];
        }
        fillCommuneSelect(state);
    }

    function renderExploitationInfo(state) {
        var box = document.getElementById("wiz-exploitation-info");
        if (!box) return;

        var exploitationSelect = document.getElementById("wiz-exploitation");
        if (!exploitationSelect) {
            box.style.display = "none";
            return;
        }

        var selectedId = parseInt(exploitationSelect.value, 10);
        var exploitation = state.exploitations.find(function (e) { return e.id === selectedId; });
        if (!exploitation) {
            box.style.display = "none";
            return;
        }

        box.style.display = "block";
        box.innerHTML = ""
            + "<div class=\"info-item\"><strong>" + esc(t("wizard_exploitation_label")) + ":</strong> " + esc(exploitation.nom_exploitation_fr || exploitation.nom_exploitation_ar || exploitation.id) + "</div>"
            + "<div class=\"info-item\"><strong>ID:</strong> " + esc(exploitation.id) + "</div>"
            + "<div class=\"info-item\"><strong>" + esc(t("wizard_commune_id")) + ":</strong> " + esc(exploitation.commune_id || "-") + "</div>"
            + "<div class=\"info-item\"><strong>" + esc(t("wizard_built_area")) + ":</strong> " + esc(exploitation.superficie_batie || "-") + "</div>";
    }

    async function loadExploitationCandidates(state) {
        if (!state.dossier.campagne_id) {
            return;
        }

        var wilayaSelect = document.getElementById("wiz-wilaya");
        var communeSelect = document.getElementById("wiz-commune");
        var exploitantInput = document.getElementById("wiz-exploitant-name");
        var exploitationInput = document.getElementById("wiz-exploitation-name");
        var exploitationIdInput = document.getElementById("wiz-exploitation-id");

        if (!wilayaSelect || !communeSelect || !exploitantInput || !exploitationInput || !exploitationIdInput) {
            return;
        }

        var query = {
            limit: 200
        };

        if (!state.recordId) {
            query.not_recensed_in_campaign = state.dossier.campagne_id;
        }

        var wilayaId = parseInt(wilayaSelect.value, 10);
        var communeId = parseInt(communeSelect.value, 10);
        var exploitantName = exploitantInput.value.trim();
        var exploitationName = exploitationInput.value.trim();
        var exploitationId = parseInt(exploitationIdInput.value, 10);

        if (Number.isFinite(wilayaId)) query.wilaya_id = wilayaId;
        if (Number.isFinite(communeId)) query.commune_id = communeId;
        if (exploitantName) query.exploitant_name = exploitantName;
        if (exploitationName) query.exploitation_name = exploitationName;
        if (Number.isFinite(exploitationId)) query.exploitation_id = exploitationId;

        var params = new URLSearchParams();
        Object.keys(query).forEach(function (key) {
            params.set(key, String(query[key]));
        });

        var data = await Api.request("/exploitations/?" + params.toString());
        state.exploitations = Array.isArray(data) ? data : [];
        fillExploitationSelect(state);
        renderExploitationInfo(state);
        if (!state.exploitations.length) {
            showWizardNoExploitationMessage(state);
        }
    }

    function bind(state, markDirty) {
        fillWilayaSelect(state);
        fillCommuneSelect(state);
        fillExploitationSelect(state);

        // Bind campagne selector if it was rendered (no pre-selected campagne)
        var campagneSelect = document.getElementById("wiz-campagne");
        if (campagneSelect) {
            campagneSelect.addEventListener("change", function () {
                var selected = parseInt(this.value, 10);
                state.dossier.campagne_id = Number.isFinite(selected) ? selected : null;
                markDirty();
                // Reload exploitations list for the chosen campaign
                if (state.dossier.campagne_id) {
                    loadExploitationCandidates(state).catch(function (err) {
                        console.error(err);
                    });
                }
            });
            // Auto-select the only active campaign if exactly one exists
            var activeCampaigns = state.campaigns.filter(function (c) { return c.statut === "active"; });
            if (activeCampaigns.length === 1 && !state.dossier.campagne_id) {
                campagneSelect.value = String(activeCampaigns[0].id);
                state.dossier.campagne_id = activeCampaigns[0].id;
                markDirty();
                loadExploitationCandidates(state).catch(function (err) { console.error(err); });
            }
        }

        var wilayaSelect = document.getElementById("wiz-wilaya");
        var refreshBtn = document.getElementById("wiz-refresh-exploitations");
        var exploitationSelect = document.getElementById("wiz-exploitation");

        var dateInput = document.getElementById("wiz-date-recensement");
        if (dateInput) {
            dateInput.value = state.dossier.date_recensement || new Date().toISOString().slice(0, 10);
        }

        if (wilayaSelect) {
            wilayaSelect.addEventListener("change", function () {
                refreshCommunesForSelectedWilaya(state).catch(function (err) {
                    console.error(err);
                });
            });
        }

        if (refreshBtn) {
            refreshBtn.addEventListener("click", function () {
                loadExploitationCandidates(state).catch(function (err) {
                    console.error(err);
                });
            });
        }

        if (exploitationSelect) {
            exploitationSelect.addEventListener("change", function () {
                var selected = parseInt(this.value, 10);
                state.dossier.exploitation_id = Number.isFinite(selected) ? selected : null;
                renderExploitationInfo(state);
                markDirty();
                if (state.dossier.exploitation_id && window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                    window.CensusWizardCore.goTo(1);
                }
            });
        }

        if (dateInput) {
            dateInput.addEventListener("change", function () {
                state.dossier.date_recensement = this.value || null;
                markDirty();
            });
        }

        if (state.context && state.context.exploitation_id) {
            state.dossier.exploitation_id = state.context.exploitation_id;
            fillExploitationSelect(state);
            renderExploitationInfo(state);
        }

        // Initial load for agent workflow
        refreshCommunesForSelectedWilaya(state)
            .then(function () {
                return loadExploitationCandidates(state);
            })
            .then(function () {
                if (!state.exploitations.length) {
                    showWizardNoExploitationMessage(state);
                }
            })
            .catch(function (err) {
                console.error(err);
            });
    }

    function showWizardNoExploitationMessage(state) {
        if (!state || !state.dossier || !state.dossier.campagne_id) return;
        if (window.UI && typeof window.UI.showToast === "function") {
            window.UI.showToast(t("wizard_no_exploitation_for_campaign"), "warning");
        }
    }

    function collect(state) {
        var exploitationSelect = document.getElementById("wiz-exploitation");
        var dateInput = document.getElementById("wiz-date-recensement");
        var exploitation = exploitationSelect ? parseInt(exploitationSelect.value, 10) : null;
        var dateValue = dateInput ? dateInput.value : null;

        state.dossier.exploitation_id = Number.isFinite(exploitation) ? exploitation : null;
        state.dossier.date_recensement = dateValue || null;
        state.dossier.sections.identification = {
            exploitation_id: state.dossier.exploitation_id,
            date_recensement: state.dossier.date_recensement
        };
    }

    async function persist() {
        // Persisted by wizard-core through the recensement root entity.
    }

    async function loadExisting(state) {
        state.dossier.sections.identification = {
            exploitation_id: state.dossier.exploitation_id || null,
            date_recensement: state.dossier.date_recensement || null
        };
    }

    function evaluate(state) {
        var section = state.dossier.sections.identification || {};
        if (!section.exploitation_id) {
            return "empty";
        }
        if (section.exploitation_id && section.date_recensement) {
            return "completed";
        }
        return "partial";
    }

    window.WizardSections = window.WizardSections || {};
    window.WizardSections.identification = {
        render: render,
        bind: bind,
        collect: collect,
        persist: persist,
        loadExisting: loadExisting,
        evaluate: evaluate
    };
})();