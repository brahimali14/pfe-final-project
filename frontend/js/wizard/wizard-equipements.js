(function () {
    function t(key) {
        return (window.I18n && typeof window.I18n.t === "function") ? window.I18n.t(key) : key;
    }

    function showWarning(message) {
        if (window.UI && typeof window.UI.showToast === "function") {
            window.UI.showToast(message, "warning");
            return;
        }
        console.warn("[wizard-equipements]", message);
    }

    function toInt(value) {
        if (value === "" || value == null) return null;
        var n = parseInt(value, 10);
        return Number.isFinite(n) ? n : null;
    }

    function toNum(value) {
        if (value === "" || value == null) return null;
        var n = parseFloat(value);
        return Number.isFinite(n) ? n : null;
    }

    async function ensureRefs(state) {
        var section = state.dossier.sections.equipements;
        if (!section.typeBatiments) {
            var batiments = await Api.request("/type_batiments/");
            section.typeBatiments = Array.isArray(batiments) ? batiments : [];
        }
        if (!section.typeMateriels) {
            var materiels = await Api.request("/type_materiels/");
            section.typeMateriels = Array.isArray(materiels) ? materiels : [];
        }
        if (!section.typeTravails) {
            var travaux = await Api.request("/type_travails/");
            section.typeTravails = Array.isArray(travaux) ? travaux : [];
        }
        if (!section.sexes) {
            var sexes = await Api.request("/sexes/");
            section.sexes = Array.isArray(sexes) ? sexes : [];
        }
        if (!section.typeTemps) {
            var temps = await Api.request("/type_temps_travails/");
            section.typeTemps = Array.isArray(temps) ? temps : [];
        }
        if (!Array.isArray(section.batimentItems)) section.batimentItems = [];
        if (!Array.isArray(section.materielItems)) section.materielItems = [];
        if (!Array.isArray(section.mainOeuvreItems)) section.mainOeuvreItems = [];
        if (!section.menage) section.menage = {};
        if (section.editingSection === undefined) section.editingSection = null;
        if (section.editingItem === undefined) section.editingItem = null;
    }

    function renderTable(title, items, refs, idKey, itemsKey, columns) {
        var html = "<h4>" + title + "</h4>";
        if (!items.length) {
            html += "<div class='crud-empty-state'>" + t("no_record") + "</div>";
        } else {
            var rows = items.map(function (item, idx) {
                var ref = refs.find(function (entry) { return entry.id === item[idKey]; }) || {};
                var cells = "<td>" + WizardCrudUtils.esc(ref.nom_fr || ref.nom_ar || item[idKey]) + "</td>";
                for (var i = 0; i < columns.length; i += 1) {
                    var column = columns[i];
                    cells += "<td>" + WizardCrudUtils.esc(item[column.key] == null ? "" : item[column.key]) + "</td>";
                }
                cells += "<td class='crud-actions'><button class='crud-button crud-edit-btn' data-action='edit' data-section='" + itemsKey + "' data-idx='" + idx + "'>" + t("edit") + "</button><button class='crud-button crud-delete-btn' data-action='delete' data-section='" + itemsKey + "' data-idx='" + idx + "'>" + t("delete") + "</button></td>";
                return "<tr>" + cells + "</tr>";
            }).join("");
            var headers = "<th>" + t("type") + "</th>";
            for (var j = 0; j < columns.length; j += 1) {
                headers += "<th>" + columns[j].label + "</th>";
            }
            headers += "<th>" + t("actions") + "</th>";
            html += "<div class='table-shell'><table class='data-table crud-table'><thead><tr>" + headers + "</tr></thead><tbody>" + rows + "</tbody></table></div>";
        }
        html += "<button class='crud-add-button' data-action='add' data-section='" + itemsKey + "'>+ " + t("add") + "</button>";
        return html;
    }

    function renderMainOeuvre(section) {
        var html = "<h4>" + t("wizard_workforce") + "</h4>";
        if (!(section.mainOeuvreItems || []).length) {
            html += "<div class='crud-empty-state'>" + t("no_record") + "</div>";
        } else {
            var rows = section.mainOeuvreItems.map(function (item, idx) {
                var travail = (section.typeTravails || []).find(function (entry) { return entry.id === item.type_travail_id; }) || {};
                var sexe = (section.sexes || []).find(function (entry) { return entry.id === item.sexe_id; }) || {};
                var temps = (section.typeTemps || []).find(function (entry) { return entry.id === item.type_temps_id; }) || {};
                return "<tr><td>" + WizardCrudUtils.esc(travail.nom_fr || travail.nom_ar || item.type_travail_id) + "</td><td>" + WizardCrudUtils.esc(sexe.nom_fr || sexe.nom_ar || item.sexe_id) + "</td><td>" + WizardCrudUtils.esc(temps.nom_fr || temps.nom_ar || item.type_temps_id) + "</td><td>" + WizardCrudUtils.esc(item.nb == null ? "" : item.nb) + "</td><td class='crud-actions'><button class='crud-button crud-edit-btn' data-action='edit' data-section='mainOeuvreItems' data-idx='" + idx + "'>" + t("edit") + "</button><button class='crud-button crud-delete-btn' data-action='delete' data-section='mainOeuvreItems' data-idx='" + idx + "'>" + t("delete") + "</button></td></tr>";
            }).join("");
            html += "<div class='table-shell'><table class='data-table crud-table'><thead><tr><th>" + t("wizard_work") + "</th><th>" + t("sex") + "</th><th>" + t("wizard_time") + "</th><th>" + t("number") + "</th><th>" + t("actions") + "</th></tr></thead><tbody>" + rows + "</tbody></table></div>";
        }
        html += "<button class='crud-add-button' data-action='add' data-section='mainOeuvreItems'>+ " + t("add") + "</button>";
        return html;
    }

    function renderModal(section) {
        if (!section.editingSection) return "";

        var item = section.editingItem || {};
        var html = "<div class='crud-modal-overlay'><div class='crud-modal'>";
        if (section.editingSection === "batimentItems") {
            var batimentOptions = (section.typeBatiments || []).map(function (entry) {
                var selected = entry.id === item.type_batiment_id ? " selected" : "";
                return "<option value='" + entry.id + "'" + selected + ">" + WizardCrudUtils.esc(entry.nom_fr || entry.nom_ar || entry.id) + "</option>";
            }).join("");
            html += "<h3>" + (item._idx !== undefined ? (t("edit") + " " + t("wizard_buildings")) : (t("add") + " " + t("wizard_buildings"))) + "</h3><div class='wizard-filters-grid'><div class='form-field'><label>" + t("type") + "</label><select id='equip-type' class='app-input'><option value=''>-- " + t("choose") + " --</option>" + batimentOptions + "</select></div><div class='form-field'><label>" + t("number") + "</label><input id='equip-nombre' class='app-input' type='number' min='0' value='" + WizardCrudUtils.esc(item.nombre == null ? "" : item.nombre) + "'></div><div class='form-field'><label>" + t("surface") + "</label><input id='equip-surface' class='app-input' type='number' min='0' step='0.01' value='" + WizardCrudUtils.esc(item.surface == null ? "" : item.surface) + "'></div></div>";
        } else if (section.editingSection === "materielItems") {
            var materielOptions = (section.typeMateriels || []).map(function (entry) {
                var selected = entry.id === item.type_materiel_id ? " selected" : "";
                return "<option value='" + entry.id + "'" + selected + ">" + WizardCrudUtils.esc(entry.nom_fr || entry.nom_ar || entry.id) + "</option>";
            }).join("");
            html += "<h3>" + (item._idx !== undefined ? (t("edit") + " " + t("wizard_equipments")) : (t("add") + " " + t("wizard_equipments"))) + "</h3><div class='wizard-filters-grid'><div class='form-field'><label>" + t("type") + "</label><select id='equip-type' class='app-input'><option value=''>-- " + t("choose") + " --</option>" + materielOptions + "</select></div><div class='form-field'><label>" + t("number") + "</label><input id='equip-nombre' class='app-input' type='number' min='0' value='" + WizardCrudUtils.esc(item.nombre == null ? "" : item.nombre) + "'></div></div>";
        } else if (section.editingSection === "mainOeuvreItems") {
            var workOptions = (section.typeTravails || []).map(function (entry) {
                var selected = entry.id === item.type_travail_id ? " selected" : "";
                return "<option value='" + entry.id + "'" + selected + ">" + WizardCrudUtils.esc(entry.nom_fr || entry.nom_ar || entry.id) + "</option>";
            }).join("");
            var sexeOptions = (section.sexes || []).map(function (entry) {
                var selected = entry.id === item.sexe_id ? " selected" : "";
                return "<option value='" + entry.id + "'" + selected + ">" + WizardCrudUtils.esc(entry.nom_fr || entry.nom_ar || entry.id) + "</option>";
            }).join("");
            var tempsOptions = (section.typeTemps || []).map(function (entry) {
                var selected = entry.id === item.type_temps_id ? " selected" : "";
                return "<option value='" + entry.id + "'" + selected + ">" + WizardCrudUtils.esc(entry.nom_fr || entry.nom_ar || entry.id) + "</option>";
            }).join("");
            html += "<h3>" + (item._idx !== undefined ? (t("edit") + " " + t("wizard_workforce")) : (t("add") + " " + t("wizard_workforce"))) + "</h3><div class='wizard-filters-grid'><div class='form-field'><label>" + t("wizard_work") + "</label><select id='equip-work' class='app-input'><option value=''>-- " + t("choose") + " --</option>" + workOptions + "</select></div><div class='form-field'><label>" + t("sex") + "</label><select id='equip-sexe' class='app-input'><option value=''>-- " + t("choose") + " --</option>" + sexeOptions + "</select></div><div class='form-field'><label>" + t("wizard_time") + "</label><select id='equip-temps' class='app-input'><option value=''>-- " + t("choose") + " --</option>" + tempsOptions + "</select></div><div class='form-field'><label>" + t("number") + "</label><input id='equip-nb' class='app-input' type='number' min='0' value='" + WizardCrudUtils.esc(item.nb == null ? "" : item.nb) + "'></div></div>";
        }

        html += "<div class='crud-form-actions'><button id='equip-save' class='app-btn app-btn-primary'>" + t("save") + "</button><button id='equip-cancel' class='app-btn app-btn-muted'>" + t("cancel") + "</button></div></div></div>";
        return html;
    }

    function render(state) {
        var section = state.dossier.sections.equipements || {};
        if (!((section.typeBatiments || []).length)) {
            return "<div class='table-state-cell'>" + t("wizard_loading_equipements_refs") + "</div>";
        }

        var menage = section.menage || {};
        return ""
            + renderTable(t("wizard_buildings"), section.batimentItems || [], section.typeBatiments || [], "type_batiment_id", "batimentItems", [{ key: "nombre", label: t("number") }, { key: "surface", label: t("surface") }])
            + renderTable(t("wizard_equipments"), section.materielItems || [], section.typeMateriels || [], "type_materiel_id", "materielItems", [{ key: "nombre", label: t("number") }])
            + renderMainOeuvre(section)
            + "<h4>" + t("wizard_household") + "</h4><div class='wizard-filters-grid'><div class='form-field'><label>" + t("wizard_people_count") + "</label><input id='wiz-menage-personnes' class='app-input' type='number' min='0' value='" + WizardCrudUtils.esc(menage.nb_personnes == null ? "" : menage.nb_personnes) + "'></div><div class='form-field'><label>" + t("wizard_adults_count") + "</label><input id='wiz-menage-adultes' class='app-input' type='number' min='0' value='" + WizardCrudUtils.esc(menage.nb_adultes == null ? "" : menage.nb_adultes) + "'></div><div class='form-field'><label>" + t("wizard_children_count") + "</label><input id='wiz-menage-enfants' class='app-input' type='number' min='0' value='" + WizardCrudUtils.esc(menage.nb_enfants == null ? "" : menage.nb_enfants) + "'></div></div>"
            + renderModal(section);
    }

    function bind(state, markDirty) {
        var section = state.dossier.sections.equipements || {};
        var needsRefresh = !((section.typeBatiments || []).length);

        ensureRefs(state).then(function () {
            if (needsRefresh && window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
            }
        }).catch(function (err) {
            console.error("[wizard-equipements] ensureRefs error:", err);
        });

        document.querySelectorAll("button[data-action='add']").forEach(function (btn) {
            btn.addEventListener("click", function (e) {
                e.preventDefault();
                section.editingSection = btn.getAttribute("data-section");
                section.editingItem = {};
                window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
            });
        });

        document.querySelectorAll("button[data-action='edit']").forEach(function (btn) {
            btn.addEventListener("click", function (e) {
                e.preventDefault();
                var itemsKey = btn.getAttribute("data-section");
                var idx = toInt(btn.getAttribute("data-idx"));
                var items = section[itemsKey] || [];
                if (idx == null || idx < 0 || idx >= items.length) return;
                section.editingSection = itemsKey;
                section.editingItem = JSON.parse(JSON.stringify(items[idx]));
                section.editingItem._idx = idx;
                window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
            });
        });

        document.querySelectorAll("button[data-action='delete']").forEach(function (btn) {
            btn.addEventListener("click", function (e) {
                e.preventDefault();
                var itemsKey = btn.getAttribute("data-section");
                var idx = toInt(btn.getAttribute("data-idx"));
                var items = section[itemsKey] || [];
                if (idx == null || idx < 0 || idx >= items.length) return;
                if (confirm(t("confirm_delete_record"))) {
                    items.splice(idx, 1);
                    markDirty();
                    window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
                }
            });
        });

        ["wiz-menage-personnes", "wiz-menage-adultes", "wiz-menage-enfants"].forEach(function (id) {
            var input = document.getElementById(id);
            if (input) {
                input.addEventListener("change", function () {
                    section.menage = {
                        nb_personnes: toInt((document.getElementById("wiz-menage-personnes") || {}).value),
                        nb_adultes: toInt((document.getElementById("wiz-menage-adultes") || {}).value),
                        nb_enfants: toInt((document.getElementById("wiz-menage-enfants") || {}).value)
                    };
                    markDirty();
                });
            }
        });

        var saveBtn = document.getElementById("equip-save");
        if (saveBtn) {
            saveBtn.addEventListener("click", function (e) {
                e.preventDefault();
                var items = section[section.editingSection] || [];
                var newItem;

                if (section.editingSection === "batimentItems") {
                    newItem = {
                        type_batiment_id: toInt(document.getElementById("equip-type").value),
                        nombre: toInt(document.getElementById("equip-nombre").value),
                        surface: toNum(document.getElementById("equip-surface").value)
                    };
                    if (!newItem.type_batiment_id || (newItem.nombre == null && newItem.surface == null)) {
                        showWarning(t("complete_form"));
                        return;
                    }
                    var currentBatIdx = section.editingItem && section.editingItem._idx !== undefined ? section.editingItem._idx : -1;
                    var duplicateBat = items.findIndex(function (row, idx) {
                        return idx !== currentBatIdx && row.type_batiment_id === newItem.type_batiment_id;
                    });
                    if (duplicateBat !== -1) {
                        showWarning(t("wizard_duplicate_building_type"));
                        return;
                    }
                } else if (section.editingSection === "materielItems") {
                    newItem = {
                        type_materiel_id: toInt(document.getElementById("equip-type").value),
                        nombre: toInt(document.getElementById("equip-nombre").value)
                    };
                    if (!newItem.type_materiel_id || newItem.nombre == null) {
                        showWarning(t("complete_form"));
                        return;
                    }
                    var currentMatIdx = section.editingItem && section.editingItem._idx !== undefined ? section.editingItem._idx : -1;
                    var duplicateMat = items.findIndex(function (row, idx) {
                        return idx !== currentMatIdx && row.type_materiel_id === newItem.type_materiel_id;
                    });
                    if (duplicateMat !== -1) {
                        showWarning(t("wizard_duplicate_equipment_type"));
                        return;
                    }
                } else {
                    newItem = {
                        type_travail_id: toInt(document.getElementById("equip-work").value),
                        sexe_id: toInt(document.getElementById("equip-sexe").value),
                        type_temps_id: toInt(document.getElementById("equip-temps").value),
                        nb: toInt(document.getElementById("equip-nb").value)
                    };
                    if (!newItem.type_travail_id || !newItem.sexe_id || !newItem.type_temps_id || newItem.nb == null) {
                        showWarning(t("complete_form"));
                        return;
                    }
                    var currentWorkIdx = section.editingItem && section.editingItem._idx !== undefined ? section.editingItem._idx : -1;
                    var duplicateWork = items.findIndex(function (row, idx) {
                        return idx !== currentWorkIdx && row.type_travail_id === newItem.type_travail_id && row.sexe_id === newItem.sexe_id && row.type_temps_id === newItem.type_temps_id;
                    });
                    if (duplicateWork !== -1) {
                        showWarning(t("wizard_duplicate_work_combo"));
                        return;
                    }
                }

                if (section.editingItem && section.editingItem._idx !== undefined) {
                    items[section.editingItem._idx] = newItem;
                } else {
                    items.push(newItem);
                }
                section.editingSection = null;
                section.editingItem = null;
                markDirty();
                window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
            });
        }

        var cancelBtn = document.getElementById("equip-cancel");
        if (cancelBtn) {
            cancelBtn.addEventListener("click", function (e) {
                e.preventDefault();
                section.editingSection = null;
                section.editingItem = null;
                window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
            });
        }
    }

    function collect() {}

    async function syncSimpleItems(recensementId, endpoint, items, idKey, bodyKeys) {
        var rows = await Api.request(endpoint + "?recensement_id=" + recensementId);
        var existing = (Array.isArray(rows) ? rows : []);

        for (var i = 0; i < items.length; i += 1) {
            var item = items[i];
            var body = {};
            for (var j = 0; j < bodyKeys.length; j += 1) {
                body[bodyKeys[j]] = item[bodyKeys[j]];
            }
            try {
                await Api.request(endpoint + recensementId + "/" + item[idKey], { method: "PUT", silent: true, body: body });
            } catch (err) {
                if (err && err.status !== 404) throw err;
                body.recensement_id = recensementId;
                body[idKey] = item[idKey];
                await Api.request(endpoint, { method: "POST", body: body });
            }
        }

        for (var k = 0; k < existing.length; k += 1) {
            var row = existing[k];
            var keep = items.some(function (item) { return item[idKey] === row[idKey]; });
            if (!keep) {
                await Api.request(endpoint + recensementId + "/" + row[idKey], { method: "DELETE" });
            }
        }
    }

    async function persist(state, recensementId) {
        var section = state.dossier.sections.equipements;
        await syncSimpleItems(recensementId, "/batiments/", section.batimentItems || [], "type_batiment_id", ["nombre", "surface"]);
        await syncSimpleItems(recensementId, "/materiels/", section.materielItems || [], "type_materiel_id", ["nombre"]);

        var mainRows = await Api.request("/main-oeuvre/?recensement_id=" + recensementId);
        var existingMain = (Array.isArray(mainRows) ? mainRows : []);
        for (var i = 0; i < (section.mainOeuvreItems || []).length; i += 1) {
            var item = section.mainOeuvreItems[i];
            var path = "/main-oeuvre/" + recensementId + "/" + item.type_travail_id + "/" + item.sexe_id + "/" + item.type_temps_id;
            try {
                await Api.request(path, { method: "PUT", silent: true, body: { nb: item.nb } });
            } catch (err2) {
                if (err2 && err2.status !== 404) throw err2;
                await Api.request("/main-oeuvre/", { method: "POST", body: { recensement_id: recensementId, type_travail_id: item.type_travail_id, sexe_id: item.sexe_id, type_temps_id: item.type_temps_id, nb: item.nb } });
            }
        }
        for (var j = 0; j < existingMain.length; j += 1) {
            var row = existingMain[j];
            var keepMain = (section.mainOeuvreItems || []).some(function (item) {
                return item.type_travail_id === row.type_travail_id && item.sexe_id === row.sexe_id && item.type_temps_id === row.type_temps_id;
            });
            if (!keepMain) {
                await Api.request("/main-oeuvre/" + recensementId + "/" + row.type_travail_id + "/" + row.sexe_id + "/" + row.type_temps_id, { method: "DELETE" });
            }
        }

        var menage = section.menage || {};
        var menageRows = await Api.request("/menage-agricole/?recensement_id=" + recensementId);
        var existingMenage = (Array.isArray(menageRows) ? menageRows : [])[0];
        var hasMenage = menage.nb_personnes != null || menage.nb_adultes != null || menage.nb_enfants != null;

        if (hasMenage) {
            try {
                await Api.request("/menage-agricole/" + recensementId, { method: "PUT", silent: true, body: { nb_personnes: menage.nb_personnes, nb_adultes: menage.nb_adultes, nb_enfants: menage.nb_enfants } });
            } catch (err3) {
                if (err3 && err3.status !== 404) throw err3;
                await Api.request("/menage-agricole/", { method: "POST", body: { recensement_id: recensementId, nb_personnes: menage.nb_personnes, nb_adultes: menage.nb_adultes, nb_enfants: menage.nb_enfants } });
            }
        } else if (existingMenage) {
            await Api.request("/menage-agricole/" + recensementId, { method: "DELETE" });
        }
    }

    async function loadExisting(state, recensementId) {
        await ensureRefs(state);
        var rows = await Promise.all([
            Api.request("/batiments/?recensement_id=" + recensementId),
            Api.request("/materiels/?recensement_id=" + recensementId),
            Api.request("/main-oeuvre/?recensement_id=" + recensementId),
            Api.request("/menage-agricole/?recensement_id=" + recensementId)
        ]);

        state.dossier.sections.equipements.batimentItems = (Array.isArray(rows[0]) ? rows[0] : []).map(function (x) {
            return { type_batiment_id: x.type_batiment_id, nombre: x.nombre, surface: x.surface };
        });
        state.dossier.sections.equipements.materielItems = (Array.isArray(rows[1]) ? rows[1] : []).map(function (x) {
            return { type_materiel_id: x.type_materiel_id, nombre: x.nombre };
        });
        state.dossier.sections.equipements.mainOeuvreItems = (Array.isArray(rows[2]) ? rows[2] : []).map(function (x) {
            return { type_travail_id: x.type_travail_id, sexe_id: x.sexe_id, type_temps_id: x.type_temps_id, nb: x.nb };
        });
        var menageRow = (Array.isArray(rows[3]) ? rows[3] : [])[0];
        state.dossier.sections.equipements.menage = menageRow ? { nb_personnes: menageRow.nb_personnes, nb_adultes: menageRow.nb_adultes, nb_enfants: menageRow.nb_enfants } : {};
    }

    function evaluate(state) {
        var section = state.dossier.sections.equipements;
        var count = (section.batimentItems || []).length + (section.materielItems || []).length + (section.mainOeuvreItems || []).length;
        var menage = section.menage || {};
        var hasMenage = menage.nb_personnes != null || menage.nb_adultes != null || menage.nb_enfants != null;
        return (count || hasMenage) ? "completed" : "empty";
    }

    window.WizardSections = window.WizardSections || {};
    window.WizardSections.equipements = {
        render: render,
        bind: bind,
        collect: collect,
        persist: persist,
        loadExisting: loadExisting,
        evaluate: evaluate
    };
})();