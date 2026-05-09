(function () {
    /**
     * wizard-cultures.js
     * Refactored to CRUD list pattern with dynamic rows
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
        console.warn("[wizard-cultures]", message);
    }

    async function ensureRefs(state) {
        var section = state.dossier.sections.cultures;
        if (!section.typeCultures) {
            var tc = await Api.request("/type_cultures/");
            section.typeCultures = Array.isArray(tc) ? tc : [];
        }
        if (!section.typeArbres) {
            var ta = await Api.request("/type_arbres/");
            section.typeArbres = Array.isArray(ta) ? ta : [];
        }
        if (!Array.isArray(section.culturesItems)) section.culturesItems = [];
        if (!Array.isArray(section.arbresItems)) section.arbresItems = [];
    }

    function render(state) {
        var section = state.dossier.sections.cultures || {};
        var typeCultures = section.typeCultures || [];
        var typeArbres = section.typeArbres || [];

        if (!typeCultures.length && !typeArbres.length) {
            return "<div class='table-state-cell'>" + t("wizard_loading_cultures_types") + "</div>";
        }

        var html = "";

        // CULTURES
        html += "<h4>" + t("wizard_cultures") + "</h4>";
        if (section.culturesItems && section.culturesItems.length > 0) {
            var cRows = section.culturesItems.map(function (item, idx) {
                var type = typeCultures.find(function (t) { return t.id === item.type_culture_id; }) || {};
                return ""
                    + "<tr>"
                    + "<td>" + WizardCrudUtils.esc(type.nom_fr || type.nom_ar || item.type_culture_id) + "</td>"
                    + "<td>" + WizardCrudUtils.esc(item.surface_sec == null ? "" : item.surface_sec) + "</td>"
                    + "<td>" + WizardCrudUtils.esc(item.surface_irrigue == null ? "" : item.surface_irrigue) + "</td>"
                    + "<td>" + WizardCrudUtils.esc(item.surface_intercalaire == null ? "" : item.surface_intercalaire) + "</td>"
                    + "<td class='crud-actions'>"
                    + "<button class='crud-button crud-edit-btn' data-action='edit-culture' data-idx='" + idx + "'>" + t("edit") + "</button>"
                    + "<button class='crud-button crud-delete-btn' data-action='delete-culture' data-idx='" + idx + "'>" + t("delete") + "</button>"
                    + "</td>"
                    + "</tr>";
            }).join("");
            html += "<div class='table-shell' style='margin-bottom:12px;'><table class='data-table crud-table'><thead><tr><th>" + t("type") + "</th><th>" + t("wizard_sec_ha") + "</th><th>" + t("wizard_irrigated_ha") + "</th><th>" + t("wizard_intercrop_ha") + "</th><th>" + t("actions") + "</th></tr></thead><tbody>" + cRows + "</tbody></table></div>";
        } else {
            html += "<div class='crud-empty-state'>" + t("wizard_no_culture") + "</div>";
        }
        html += "<button class='crud-add-button' data-action='add-culture'>+ " + t("wizard_add_culture") + "</button>";

        // ARBRES
        html += "<h4 style='margin-top:24px;'>" + t("wizard_trees") + "</h4>";
        if (section.arbresItems && section.arbresItems.length > 0) {
            var aRows = section.arbresItems.map(function (item, idx) {
                var type = typeArbres.find(function (t) { return t.id === item.type_arbre_id; }) || {};
                return ""
                    + "<tr>"
                    + "<td>" + WizardCrudUtils.esc(type.nom_fr || type.nom_ar || item.type_arbre_id) + "</td>"
                    + "<td>" + WizardCrudUtils.esc(item.nombre == null ? "" : item.nombre) + "</td>"
                    + "<td class='crud-actions'>"
                    + "<button class='crud-button crud-edit-btn' data-action='edit-arbre' data-idx='" + idx + "'>" + t("edit") + "</button>"
                    + "<button class='crud-button crud-delete-btn' data-action='delete-arbre' data-idx='" + idx + "'>" + t("delete") + "</button>"
                    + "</td>"
                    + "</tr>";
            }).join("");
            html += "<div class='table-shell' style='margin-bottom:12px;'><table class='data-table crud-table'><thead><tr><th>" + t("type") + "</th><th>" + t("number") + "</th><th>" + t("actions") + "</th></tr></thead><tbody>" + aRows + "</tbody></table></div>";
        } else {
            html += "<div class='crud-empty-state'>" + t("wizard_no_tree") + "</div>";
        }
        html += "<button class='crud-add-button' data-action='add-arbre'>+ " + t("wizard_add_tree") + "</button>";

        // Formulaire modal si en édition/création
        if (section.showForm) {
            var editType = section.formType; // 'culture' ou 'arbre'
            var item = section.formItem || {};
            var isEdit = item._idx !== undefined;
            var title = (editType === 'arbre') ? (isEdit ? t("wizard_edit_tree") : t("wizard_add_tree")) : (isEdit ? t("wizard_edit_culture") : t("wizard_add_culture"));

            var typeField = "";
            var fieldsHtml = "";

            if (editType === 'culture') {
                var cOpts = typeCultures.map(function (t) {
                    var sel = t.id === item.type_culture_id ? " selected" : "";
                    return "<option value='" + t.id + "'" + sel + ">" + WizardCrudUtils.esc(t.nom_fr || t.nom_ar) + "</option>";
                }).join("");
                typeField = "<div class='form-field'><label>" + t("type") + " *</label><select id='cf-type' class='app-input'><option>-- " + t("choose") + " --</option>" + cOpts + "</select></div>";
                fieldsHtml = typeField
                    + "<div class='form-field'><label>" + t("wizard_sec_ha") + "</label><input id='cf-sec' type='number' min='0' step='0.01' class='app-input' value='" + WizardCrudUtils.esc(item.surface_sec || "") + "'></div>"
                    + "<div class='form-field'><label>" + t("wizard_irrigated_ha") + "</label><input id='cf-irr' type='number' min='0' step='0.01' class='app-input' value='" + WizardCrudUtils.esc(item.surface_irrigue || "") + "'></div>"
                    + "<div class='form-field'><label>" + t("wizard_intercrop_ha") + "</label><input id='cf-inter' type='number' min='0' step='0.01' class='app-input' value='" + WizardCrudUtils.esc(item.surface_intercalaire || "") + "'></div>";
            } else { // arbre
                var aOpts = typeArbres.map(function (t) {
                    var sel = t.id === item.type_arbre_id ? " selected" : "";
                    return "<option value='" + t.id + "'" + sel + ">" + WizardCrudUtils.esc(t.nom_fr || t.nom_ar) + "</option>";
                }).join("");
                typeField = "<div class='form-field'><label>" + t("type") + " *</label><select id='af-type' class='app-input'><option>-- " + t("choose") + " --</option>" + aOpts +  "</select></div>";
                fieldsHtml = typeField
                    + "<div class='form-field'><label>" + t("number") + "</label><input id='af-nombre' type='number' min='0' class='app-input' value='" + WizardCrudUtils.esc(item.nombre || "") + "'></div>";
            }

            html += ""
                + "<div class='crud-modal-overlay'>"
                + "<div class='crud-modal'>"
                + "<h3>" + title + "</h3>"
                + "<div class='wizard-filters-grid'>" + fieldsHtml + "</div>"
                + "<div class='crud-form-actions'>"
                + "<button id='culture-form-save' class='app-btn app-btn-primary'>" + t("save") + "</button>"
                + "<button id='culture-form-cancel' class='app-btn app-btn-muted'>" + t("cancel") + "</button>"
                + "</div>"
                + "</div>"
                + "</div>";
        }

        return html;
    }

    function bind(state, markDirty) {
        var section = state.dossier.sections.cultures || {};
        var needsRefresh = !((section.typeCultures || []).length);

        ensureRefs(state).then(function () {
            if (needsRefresh && window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
            }
        }).catch(function (err) {
            console.error("[wizard-cultures] ensureRefs error:", err);
        });

        // Boutons Ajouter
        document.querySelectorAll("button[data-action='add-culture']").forEach(function (btn) {
            btn.addEventListener("click", function (e) {
                e.preventDefault();
                section.formType = "culture";
                section.formItem = { type_culture_id: null, surface_sec: null, surface_irrigue: null, surface_intercalaire: null };
                section.showForm = true;
                if (window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                    window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
                }
            });
        });

        document.querySelectorAll("button[data-action='add-arbre']").forEach(function (btn) {
            btn.addEventListener("click", function (e) {
                e.preventDefault();
                section.formType = "arbre";
                section.formItem = { type_arbre_id: null, nombre: null };
                section.showForm = true;
                if (window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                    window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
                }
            });
        });

        // Edit/Delete Cultures
        document.querySelectorAll("button[data-action='edit-culture']").forEach(function (btn) {
            btn.addEventListener("click", function (e) {
                e.preventDefault();
                var idx = toInt(btn.getAttribute("data-idx"));
                if (idx != null && idx < section.culturesItems.length) {
                    section.formType = "culture";
                    section.formItem = JSON.parse(JSON.stringify(section.culturesItems[idx]));
                    section.formItem._idx = idx;
                    section.showForm = true;
                    if (window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                        window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
                    }
                }
            });
        });

        document.querySelectorAll("button[data-action='delete-culture']").forEach(function (btn) {
            btn.addEventListener("click", function (e) {
                e.preventDefault();
                var idx = toInt(btn.getAttribute("data-idx"));
                if (idx != null && idx < section.culturesItems.length) {
                    if (confirm(t("wizard_confirm_delete_culture"))) {
                        section.culturesItems.splice(idx, 1);
                        markDirty();
                        if (window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                            window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
                        }
                    }
                }
            });
        });

        // Edit/Delete Arbres
        document.querySelectorAll("button[data-action='edit-arbre']").forEach(function (btn) {
            btn.addEventListener("click", function (e) {
                e.preventDefault();
                var idx = toInt(btn.getAttribute("data-idx"));
                if (idx != null && idx < section.arbresItems.length) {
                    section.formType = "arbre";
                    section.formItem = JSON.parse(JSON.stringify(section.arbresItems[idx]));
                    section.formItem._idx = idx;
                    section.showForm = true;
                    if (window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                        window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
                    }
                }
            });
        });

        document.querySelectorAll("button[data-action='delete-arbre']").forEach(function (btn) {
            btn.addEventListener("click", function (e) {
                e.preventDefault();
                var idx = toInt(btn.getAttribute("data-idx"));
                if (idx != null && idx < section.arbresItems.length) {
                    if (confirm(t("wizard_confirm_delete_tree"))) {
                        section.arbresItems.splice(idx, 1);
                        markDirty();
                        if (window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                            window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
                        }
                    }
                }
            });
        });

        // Form submit
        var saveBtn = document.getElementById("culture-form-save");
        var cancelBtn = document.getElementById("culture-form-cancel");

        if (saveBtn) {
            saveBtn.addEventListener("click", function (e) {
                e.preventDefault();
                var editType = section.formType;

                if (editType === "culture") {
                    var typeId = toInt(document.getElementById("cf-type").value);
                    var sec = toNum(document.getElementById("cf-sec").value);
                    var irr = toNum(document.getElementById("cf-irr").value);
                    var inter = toNum(document.getElementById("cf-inter").value);

                    if (!typeId || (sec == null && irr == null && inter == null)) {
                        showWarning(t("complete_form"));
                        return;
                    }

                    var newItem = { type_culture_id: typeId, surface_sec: sec, surface_irrigue: irr, surface_intercalaire: inter };
                    var currentCultureIdx = section.formItem && section.formItem._idx !== undefined ? section.formItem._idx : -1;
                    var duplicateCulture = (section.culturesItems || []).findIndex(function (row, idx) {
                        return idx !== currentCultureIdx && row.type_culture_id === typeId;
                    });
                    if (duplicateCulture !== -1) {
                        showWarning(t("wizard_duplicate_culture_type"));
                        return;
                    }
                    if (section.formItem._idx !== undefined) {
                        section.culturesItems[section.formItem._idx] = newItem;
                    } else {
                        section.culturesItems.push(newItem);
                    }
                } else { // arbre
                    var typeAId = toInt(document.getElementById("af-type").value);
                    var nombre = toInt(document.getElementById("af-nombre").value);

                    if (!typeAId || nombre == null) {
                        showWarning(t("complete_form"));
                        return;
                    }

                    var newArbre = { type_arbre_id: typeAId, nombre: nombre };
                    var currentArbreIdx = section.formItem && section.formItem._idx !== undefined ? section.formItem._idx : -1;
                    var duplicateArbre = (section.arbresItems || []).findIndex(function (row, idx) {
                        return idx !== currentArbreIdx && row.type_arbre_id === typeAId;
                    });
                    if (duplicateArbre !== -1) {
                        showWarning(t("wizard_duplicate_tree_type"));
                        return;
                    }
                    if (section.formItem._idx !== undefined) {
                        section.arbresItems[section.formItem._idx] = newArbre;
                    } else {
                        section.arbresItems.push(newArbre);
                    }
                }

                section.formItem = null;
                section.formType = null;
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
                section.formItem = null;
                section.formType = null;
                section.showForm = false;
                if (window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                    window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
                }
            });
        }
    }

    function collect(state) {
        // state.dossier.sections.cultures already has culturesItems and arbresItems
    }

    async function persist(state, recensementId) {
        var section = state.dossier.sections.cultures;
        var scopedCultures = await Api.getCultures(recensementId);
        var existingCultures = Array.isArray(scopedCultures) ? scopedCultures : [];
        var scopedArbres = await Api.getArbres(recensementId);
        var existingArbres = Array.isArray(scopedArbres) ? scopedArbres : [];

        // Persist cultures
        var cultures = section.culturesItems || [];
        for (var i = 0; i < cultures.length; i += 1) {
            var c = cultures[i];
            try {
                await Api.request("/cultures/" + recensementId + "/" + c.type_culture_id, {
                    method: "PUT",
                    silent: true,
                    body: { surface_sec: c.surface_sec, surface_irrigue: c.surface_irrigue, surface_intercalaire: c.surface_intercalaire }
                });
            } catch (err) {
                if (err && err.status !== 404) throw err;
                await Api.request("/cultures/", {
                    method: "POST",
                    body: { recensement_id: recensementId, type_culture_id: c.type_culture_id, surface_sec: c.surface_sec, surface_irrigue: c.surface_irrigue, surface_intercalaire: c.surface_intercalaire }
                });
            }
        }

        // Persist arbres
        var arbres = section.arbresItems || [];
        for (var j = 0; j < arbres.length; j += 1) {
            var a = arbres[j];
            try {
                await Api.request("/arbres/" + recensementId + "/" + a.type_arbre_id, {
                    method: "PUT",
                    silent: true,
                    body: { nombre: a.nombre }
                });
            } catch (err2) {
                if (err2 && err2.status !== 404) throw err2;
                await Api.request("/arbres/", {
                    method: "POST",
                    body: { recensement_id: recensementId, type_arbre_id: a.type_arbre_id, nombre: a.nombre }
                });
            }
        }

        for (var k = 0; k < existingCultures.length; k += 1) {
            var existingCulture = existingCultures[k];
            var keepCulture = cultures.some(function (item) { return item.type_culture_id === existingCulture.type_culture_id; });
            if (!keepCulture) {
                await Api.request("/cultures/" + recensementId + "/" + existingCulture.type_culture_id, { method: "DELETE" });
            }
        }

        for (var m = 0; m < existingArbres.length; m += 1) {
            var existingArbre = existingArbres[m];
            var keepArbre = arbres.some(function (item) { return item.type_arbre_id === existingArbre.type_arbre_id; });
            if (!keepArbre) {
                await Api.request("/arbres/" + recensementId + "/" + existingArbre.type_arbre_id, { method: "DELETE" });
            }
        }
    }

    async function loadExisting(state, recensementId) {
        await ensureRefs(state);
        try {
            var cAll = await Api.getCultures(recensementId);
            var aAll = await Api.getArbres(recensementId);
            
            state.dossier.sections.cultures.culturesItems = (Array.isArray(cAll) ? cAll : [])
                .map(function (x) {
                    return { type_culture_id: x.type_culture_id, surface_sec: x.surface_sec, surface_irrigue: x.surface_irrigue, surface_intercalaire: x.surface_intercalaire };
                });

            state.dossier.sections.cultures.arbresItems = (Array.isArray(aAll) ? aAll : [])
                .map(function (x) { return { type_arbre_id: x.type_arbre_id, nombre: x.nombre }; });
        } catch (err) {
            console.error("[wizard-cultures] loadExisting error:", err);
        }
    }

    function evaluate(state) {
        var section = state.dossier.sections.cultures;
        var count = (section.culturesItems || []).length + (section.arbresItems || []).length;
        return count > 0 ? "completed" : "empty";
    }

    window.WizardSections = window.WizardSections || {};
    window.WizardSections.cultures = {
        render: render,
        bind: bind,
        collect: collect,
        persist: persist,
        loadExisting: loadExisting,
        evaluate: evaluate
    };
})();