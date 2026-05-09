(function () {
    /**
     * wizard-superficie.js
     * 
     * Section Superficie du wizard - Capture des superficies par type
     * Utilise pattern CRUD avec liste dynamique
     */

    function toNum(value) {
        if (value === "" || value == null) return null;
        var n = parseFloat(value);
        return Number.isFinite(n) ? n : null;
    }

    function toInt(value) {
        if (value === "" || value == null) return null;
        var n = parseInt(value, 10);
        return Number.isFinite(n) ? n : null;
    }

    function t(key) {
        return (window.I18n && typeof window.I18n.t === "function") ? window.I18n.t(key) : key;
    }

    function showWarning(message) {
        if (window.UI && typeof window.UI.showToast === "function") {
            window.UI.showToast(message, "warning");
            return;
        }
        console.warn("[wizard-superficie]", message);
    }

    async function ensureRefs(state) {
        var section = state.dossier.sections.superficies;
        if (!section.types) {
            var types = await Api.request("/type_superficies/");
            section.types = Array.isArray(types) ? types : [];
        }
        if (!Array.isArray(section.items)) {
            section.items = [];
        }
    }

    function render(state) {
        var section = state.dossier.sections.superficies || {};
        var types = section.types || [];
        
        if (!types.length) {
            return "<div class='table-state-cell'>" + t("wizard_loading_superficies_types") + "</div>";
        }

        var html = "";

        // Tableau des enregistrements existants
        if (section.items && section.items.length > 0) {
            var rows = section.items.map(function (item, idx) {
                var type = types.find(function (t) { return t.id === item.type_superficie_id; }) || {};
                var typeName = WizardCrudUtils.esc(type.nom_fr || type.nom_ar || ("Type " + item.type_superficie_id));
                var sec = item.surface_sec == null ? "" : item.surface_sec;
                var irr = item.surface_irrigue == null ? "" : item.surface_irrigue;
                
                return ""
                    + "<tr data-item-index='" + idx + "'>"
                    + "<td>" + typeName + "</td>"
                    + "<td>" + WizardCrudUtils.esc(sec) + "</td>"
                    + "<td>" + WizardCrudUtils.esc(irr) + "</td>"
                    + "<td class='crud-actions'>"
                        + "<button class='crud-button crud-edit-btn' data-action='edit-superficie' data-index='" + idx + "'>" + t("edit") + "</button>"
                        + "<button class='crud-button crud-delete-btn' data-action='delete-superficie' data-index='" + idx + "'>" + t("delete") + "</button>"
                    + "</td>"
                    + "</tr>";
            }).join("");

            html += ""
                + "<div class='table-shell' style='margin-bottom:16px;'>"
                + "<table class='data-table crud-table'>"
                + "<thead><tr><th>" + t("wizard_type_superficie") + "</th><th>" + t("wizard_surface_sec") + "</th><th>" + t("wizard_surface_irrigue") + "</th><th>" + t("actions") + "</th></tr></thead>"
                + "<tbody id='superficie-items-body'>" + rows + "</tbody>"
                + "</table>"
                + "</div>";
        } else {
            html += "<div class='crud-empty-state'>" + t("wizard_no_superficie") + "</div>";
        }

        // Bouton Ajouter
        html += "<button id='superficie-add-btn' class='crud-add-button'>+ " + t("wizard_add_superficie") + "</button>";

        // Formulaire modal (caché par défaut)
        if (section.showForm) {
            var formItem = section.editingItem;
            var isEdit = formItem && formItem._index !== undefined;
            var typeId = formItem ? formItem.type_superficie_id : null;
            var sec = formItem ? (formItem.surface_sec || "") : "";
            var irr = formItem ? (formItem.surface_irrigue || "") : "";

            var typeOptions = types.map(function (t) {
                var selected = t.id === typeId ? " selected" : "";
                var label = t.nom_fr || t.nom_ar || ("Type " + t.id);
                return "<option value='" + t.id + "'" + selected + ">" + WizardCrudUtils.esc(label) + "</option>";
            }).join("");

            // Vérifier doublons si édition nouvelle
            var existingOfType = section.items.find(function (item) {
                return item.type_superficie_id === typeId && (formItem._index === undefined || formItem._index !== section.items.indexOf(item));
            });

            html += ""
                + "<div class='crud-modal-overlay' id='superficie-form-overlay'>"
                + "<div class='crud-modal'>"
                + "<h3>" + (isEdit ? t("wizard_edit_superficie") : t("wizard_create_superficie")) + "</h3>"
                + (existingOfType && !isEdit ? "<div class='crud-errors'><ul><li>" + t("wizard_duplicate_superficie_type") + "</li></ul></div>" : "")
                + "<div class='wizard-filters-grid'>"
                + "<div class='form-field'>"
                + "<label for='sf-type'>" + t("wizard_type_superficie") + " *</label>"
                + "<select id='sf-type' class='app-input'><option value=''>-- " + t("choose") + " --</option>" + typeOptions + "</select>"
                + "</div>"
                + "<div class='form-field'>"
                + "<label for='sf-sec'>" + t("wizard_surface_sec") + "</label>"
                + "<input id='sf-sec' class='app-input' type='number' min='0' step='0.01' value='" + WizardCrudUtils.esc(sec) + "'>"
                + "</div>"
                + "<div class='form-field'>"
                + "<label for='sf-irr'>" + t("wizard_surface_irrigue") + "</label>"
                + "<input id='sf-irr' class='app-input' type='number' min='0' step='0.01' value='" + WizardCrudUtils.esc(irr) + "'>"
                + "</div>"
                + "</div>"
                + "<div class='crud-form-actions'>"
                + "<button id='superficie-form-submit' class='app-btn app-btn-primary'>" + t("save") + "</button>"
                + "<button id='superficie-form-cancel' class='app-btn app-btn-muted'>" + t("cancel") + "</button>"
                + "</div>"
                + "</div>"
                + "</div>";
        }

        return html;
    }

    function bind(state, markDirty) {
        var section = state.dossier.sections.superficies || {};
        var needsRefresh = !((section.types || []).length);
        
        ensureRefs(state).then(function () {
            if (needsRefresh && window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
            }
        }).catch(function (err) {
            console.error("[wizard-superficie] ensureRefs error:", err);
        });

        // Bouton Ajouter
        var addBtn = document.getElementById("superficie-add-btn");
        if (addBtn) {
            addBtn.addEventListener("click", function (e) {
                e.preventDefault();
                section.editingItem = { type_superficie_id: null, surface_sec: null, surface_irrigue: null };
                section.showForm = true;
                if (window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                    window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
                }
            });
        }

        // Boutons Modifier/Supprimer
        document.querySelectorAll("button[data-action='edit-superficie']").forEach(function (btn) {
            btn.addEventListener("click", function (e) {
                e.preventDefault();
                var idx = toInt(btn.getAttribute("data-index"));
                if (idx != null && idx >= 0 && idx < section.items.length) {
                    section.editingItem = JSON.parse(JSON.stringify(section.items[idx]));
                    section.editingItem._index = idx;
                    section.showForm = true;
                    if (window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                        window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
                    }
                }
            });
        });

        document.querySelectorAll("button[data-action='delete-superficie']").forEach(function (btn) {
            btn.addEventListener("click", function (e) {
                e.preventDefault();
                var idx = toInt(btn.getAttribute("data-index"));
                if (idx != null && idx >= 0 && idx < section.items.length) {
                    if (confirm(t("wizard_confirm_delete_superficie"))) {
                        section.items.splice(idx, 1);
                        markDirty();
                        if (window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                            window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
                        }
                    }
                }
            });
        });

        // Formulaire
        var submitBtn = document.getElementById("superficie-form-submit");
        var cancelBtn = document.getElementById("superficie-form-cancel");
        
        if (submitBtn) {
            submitBtn.addEventListener("click", function (e) {
                e.preventDefault();
                var typeSelect = document.getElementById("sf-type");
                var secInput = document.getElementById("sf-sec");
                var irrInput = document.getElementById("sf-irr");

                if (!typeSelect || !secInput || !irrInput) return;

                var typeId = toInt(typeSelect.value);
                var sec = toNum(secInput.value);
                var irr = toNum(irrInput.value);

                if (!typeId || (sec == null && irr == null)) {
                    showWarning(t("wizard_fill_type_and_surface"));
                    return;
                }

                var currentIdx = section.editingItem && section.editingItem._index !== undefined ? section.editingItem._index : -1;
                var duplicateIdx = (section.items || []).findIndex(function (item, idx) {
                    return idx !== currentIdx && item.type_superficie_id === typeId;
                });
                if (duplicateIdx !== -1) {
                    showWarning(t("wizard_duplicate_superficie_type"));
                    return;
                }

                if (section.editingItem._index !== undefined) {
                    // Édition
                    section.items[section.editingItem._index] = {
                        type_superficie_id: typeId,
                        surface_sec: sec,
                        surface_irrigue: irr
                    };
                } else {
                    // Création
                    section.items.push({
                        type_superficie_id: typeId,
                        surface_sec: sec,
                        surface_irrigue: irr
                    });
                }

                section.editingItem = null;
                section.showForm = false;
                markDirty();
                if (window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                    window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
                }
            });
        }

        if (cancelBtn) {
            cancelBtn.addEventListener("click", function (e) {
                e.preventDefault();
                section.editingItem = null;
                section.showForm = false;
                if (window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                    window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
                }
            });
        }
    }

    function collect(state) {
        var section = state.dossier.sections.superficies;
        // collectCurrentSection() appellera collect() après bind()
        // Les items sont déjà dans section.items
    }

    async function persist(state, recensementId) {
        var section = state.dossier.sections.superficies;
        var items = section.items || [];

        // Récupérer items existants pour savoir lesquels supprimer
        var existing = [];
        try {
            var allSuperficies = await Api.request("/superficies/?recensement_id=" + recensementId);
            existing = Array.isArray(allSuperficies) ? allSuperficies : [];
        } catch (err) {
            // Pas de données existantes, on continue
        }

        // Mettre à jour ou créer items
        for (var i = 0; i < items.length; i += 1) {
            var item = items[i];
            if (!item.type_superficie_id) continue;

            try {
                await Api.request("/superficies/" + recensementId + "/" + item.type_superficie_id, {
                    method: "PUT",
                    silent: true,
                    body: {
                        surface_sec: item.surface_sec,
                        surface_irrigue: item.surface_irrigue
                    }
                });
            } catch (err) {
                if (err && err.status !== 404) throw err;
                await Api.request("/superficies/", {
                    method: "POST",
                    body: {
                        recensement_id: recensementId,
                        type_superficie_id: item.type_superficie_id,
                        surface_sec: item.surface_sec,
                        surface_irrigue: item.surface_irrigue
                    }
                });
            }
        }

        // Supprimer items qui ne sont plus dans la liste
        for (var j = 0; j < existing.length; j += 1) {
            var ex = existing[j];
            var stillExists = items.some(function (item) { return item.type_superficie_id === ex.type_superficie_id; });
            if (!stillExists) {
                try {
                    await Api.request("/superficies/" + recensementId + "/" + ex.type_superficie_id, { method: "DELETE" });
                } catch (err) {
                    console.error("[wizard-superficie] delete error:", err);
                }
            }
        }
    }

    async function loadExisting(state, recensementId) {
        await ensureRefs(state);
        try {
            var allSuperficies = await Api.request("/superficies/?recensement_id=" + recensementId);
            var filtered = (Array.isArray(allSuperficies) ? allSuperficies : [])
                .map(function (x) {
                    return {
                        type_superficie_id: x.type_superficie_id,
                        surface_sec: x.surface_sec,
                        surface_irrigue: x.surface_irrigue
                    };
                });
            state.dossier.sections.superficies.items = filtered;
        } catch (err) {
            console.error("[wizard-superficie] loadExisting error:", err);
            state.dossier.sections.superficies.items = [];
        }
    }

    function evaluate(state) {
        var section = state.dossier.sections.superficies;
        var count = (section.items || []).length;
        if (!count) return "empty";
        return "completed";
    }

    window.WizardSections = window.WizardSections || {};
    window.WizardSections.superficies = {
        render: render,
        bind: bind,
        collect: collect,
        persist: persist,
        loadExisting: loadExisting,
        evaluate: evaluate
    };
})();