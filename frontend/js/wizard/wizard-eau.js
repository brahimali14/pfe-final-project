(function () {
    function t(key) {
        return (window.I18n && typeof window.I18n.t === "function") ? window.I18n.t(key) : key;
    }

    function showWarning(message) {
        if (window.UI && typeof window.UI.showToast === "function") {
            window.UI.showToast(message, "warning");
            return;
        }
        console.warn("[wizard-eau]", message);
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

    function getIntrantKeys() {
        return ["semences_selectionnees", "semences_certifiees", "bio", "semences_ferme", "engrais_azotes", "engrais_phosphates", "engrais_mineraux", "fumier_organique", "produits_phytosanitaires"];
    }

    function getIntrantLabels() {
        return {
            semences_selectionnees: t("wizard_intrant_selected_seeds"),
            semences_certifiees: t("wizard_intrant_certified_seeds"),
            bio: t("wizard_intrant_bio"),
            semences_ferme: t("wizard_intrant_farm_seeds"),
            engrais_azotes: t("wizard_intrant_nitrogen_fertilizer"),
            engrais_phosphates: t("wizard_intrant_phosphate_fertilizer"),
            engrais_mineraux: t("wizard_intrant_mineral_fertilizer"),
            fumier_organique: t("wizard_intrant_organic_manure"),
            produits_phytosanitaires: t("wizard_intrant_phytosanitary")
        };
    }

    async function ensureRefs(state) {
        var section = state.dossier.sections.eau;
        if (!section.typeOuvrages) {
            var ouvrages = await Api.request("/type_ouvrage_eaus/");
            section.typeOuvrages = Array.isArray(ouvrages) ? ouvrages : [];
        }
        if (!section.modeIrrigations) {
            var modes = await Api.request("/mode_irrigations/");
            section.modeIrrigations = Array.isArray(modes) ? modes : [];
        }
        if (!Array.isArray(section.ouvrageItems)) section.ouvrageItems = [];
        if (!Array.isArray(section.irrigationItems)) section.irrigationItems = [];
        if (!section.intrants) section.intrants = {};
        if (section.editingSection === undefined) section.editingSection = null;
        if (section.editingItem === undefined) section.editingItem = null;
    }

    function renderTable(title, items, refs, idKey, valueKey, itemsKey, valueLabel) {
        var html = "<h4>" + title + "</h4>";
        if (!items.length) {
            html += "<div class='crud-empty-state'>" + t("no_record") + "</div>";
        } else {
            var rows = items.map(function (item, idx) {
                var ref = refs.find(function (entry) { return entry.id === item[idKey]; }) || {};
                return "<tr><td>" + WizardCrudUtils.esc(ref.nom_fr || ref.nom_ar || item[idKey]) + "</td><td>" + WizardCrudUtils.esc(item[valueKey] == null ? "" : item[valueKey]) + "</td><td class='crud-actions'><button class='crud-button crud-edit-btn' data-action='edit' data-section='" + itemsKey + "' data-idx='" + idx + "'>" + t("edit") + "</button><button class='crud-button crud-delete-btn' data-action='delete' data-section='" + itemsKey + "' data-idx='" + idx + "'>" + t("delete") + "</button></td></tr>";
            }).join("");
            html += "<div class='table-shell'><table class='data-table crud-table'><thead><tr><th>" + t("type") + "</th><th>" + valueLabel + "</th><th>" + t("actions") + "</th></tr></thead><tbody>" + rows + "</tbody></table></div>";
        }
        html += "<button class='crud-add-button' data-action='add' data-section='" + itemsKey + "'>+ " + t("add") + "</button>";
        return html;
    }

    function renderModal(section) {
        if (!section.editingSection) return "";

        var isOuvrage = section.editingSection === "ouvrageItems";
        var item = section.editingItem || {};
        var refs = isOuvrage ? (section.typeOuvrages || []) : (section.modeIrrigations || []);
        var idKey = isOuvrage ? "type_ouvrage_id" : "mode_irrigation_id";
        var valueKey = isOuvrage ? "nombre" : "surface";
        var valueLabel = isOuvrage ? t("number") : t("wizard_surface_sec");
        var typeLabel = isOuvrage ? t("wizard_water_work_type") : t("wizard_irrigation_mode");
        var options = refs.map(function (entry) {
            var selected = entry.id === item[idKey] ? " selected" : "";
            return "<option value='" + entry.id + "'" + selected + ">" + WizardCrudUtils.esc(entry.nom_fr || entry.nom_ar || entry.id) + "</option>";
        }).join("");

        return "<div class='crud-modal-overlay'><div class='crud-modal'><h3>" + (item._idx !== undefined ? (isOuvrage ? t("wizard_edit_water_work") : t("wizard_edit_irrigation")) : (isOuvrage ? t("wizard_add_water_work") : t("wizard_add_irrigation"))) + "</h3><div class='wizard-filters-grid'><div class='form-field'><label>" + typeLabel + "</label><select id='eau-type' class='app-input'><option value=''>-- " + t("choose") + " --</option>" + options + "</select></div><div class='form-field'><label>" + valueLabel + "</label><input id='eau-value' class='app-input' type='number' min='0' step='" + (isOuvrage ? "1" : "0.01") + "' value='" + WizardCrudUtils.esc(item[valueKey] == null ? "" : item[valueKey]) + "'></div></div><div class='crud-form-actions'><button id='eau-save' class='app-btn app-btn-primary'>" + t("save") + "</button><button id='eau-cancel' class='app-btn app-btn-muted'>" + t("cancel") + "</button></div></div></div>";
    }

    function render(state) {
        var section = state.dossier.sections.eau || {};
        if (!((section.typeOuvrages || []).length)) {
            return "<div class='table-state-cell'>" + t("wizard_loading_water_refs") + "</div>";
        }

        var html = "";
        html += renderTable(t("wizard_water_works"), section.ouvrageItems || [], section.typeOuvrages || [], "type_ouvrage_id", "nombre", "ouvrageItems", t("number"));
        html += renderTable(t("wizard_irrigation"), section.irrigationItems || [], section.modeIrrigations || [], "mode_irrigation_id", "surface", "irrigationItems", t("wizard_surface_sec"));
        html += "<h4>" + t("wizard_inputs") + "</h4><div class='wizard-filters-grid'>";
        var labels = getIntrantLabels();
        var keys = getIntrantKeys();
        for (var i = 0; i < keys.length; i += 1) {
            html += "<label style='display:flex;gap:8px;align-items:center;'><input class='eau-intrant' type='checkbox' data-key='" + keys[i] + "' " + (section.intrants[keys[i]] ? "checked" : "") + ">" + labels[keys[i]] + "</label>";
        }
        html += "</div>" + renderModal(section);
        return html;
    }

    function bind(state, markDirty) {
        var section = state.dossier.sections.eau || {};
        var needsRefresh = !((section.typeOuvrages || []).length);

        ensureRefs(state).then(function () {
            if (needsRefresh && window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
            }
        }).catch(function (err) {
            console.error("[wizard-eau] ensureRefs error:", err);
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

        document.querySelectorAll("input.eau-intrant").forEach(function (input) {
            input.addEventListener("change", function () {
                section.intrants[input.getAttribute("data-key")] = input.checked;
                markDirty();
            });
        });

        var saveBtn = document.getElementById("eau-save");
        if (saveBtn) {
            saveBtn.addEventListener("click", function (e) {
                e.preventDefault();
                var isOuvrage = section.editingSection === "ouvrageItems";
                var items = section[section.editingSection] || [];
                var typeId = toInt(document.getElementById("eau-type").value);
                var value = isOuvrage ? toInt(document.getElementById("eau-value").value) : toNum(document.getElementById("eau-value").value);
                if (!typeId || value == null) {
                    showWarning(t("complete_form"));
                    return;
                }
                var item = isOuvrage ? { type_ouvrage_id: typeId, nombre: value } : { mode_irrigation_id: typeId, surface: value };
                var idKey = isOuvrage ? "type_ouvrage_id" : "mode_irrigation_id";
                var currentIdx = section.editingItem && section.editingItem._idx !== undefined ? section.editingItem._idx : -1;
                var duplicateIdx = items.findIndex(function (row, idx) {
                    return idx !== currentIdx && row[idKey] === typeId;
                });
                if (duplicateIdx !== -1) {
                    showWarning(t("duplicate_type_exists"));
                    return;
                }
                if (section.editingItem && section.editingItem._idx !== undefined) {
                    items[section.editingItem._idx] = item;
                } else {
                    items.push(item);
                }
                section.editingSection = null;
                section.editingItem = null;
                markDirty();
                window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
            });
        }

        var cancelBtn = document.getElementById("eau-cancel");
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

    async function syncSimpleItems(recensementId, endpoint, items, keyName, bodyName) {
        var rows = await Api.request(endpoint + "?recensement_id=" + recensementId);
        var existing = (Array.isArray(rows) ? rows : []);

        for (var i = 0; i < items.length; i += 1) {
            var item = items[i];
            try {
                await Api.request(endpoint + recensementId + "/" + item[keyName], { method: "PUT", silent: true, body: (function () { var body = {}; body[bodyName] = item[bodyName]; return body; })() });
            } catch (err) {
                if (err && err.status !== 404) throw err;
                await Api.request(endpoint, { method: "POST", body: (function () { var body = { recensement_id: recensementId }; body[keyName] = item[keyName]; body[bodyName] = item[bodyName]; return body; })() });
            }
        }

        for (var j = 0; j < existing.length; j += 1) {
            var row = existing[j];
            var keep = items.some(function (item) { return item[keyName] === row[keyName]; });
            if (!keep) {
                await Api.request(endpoint + recensementId + "/" + row[keyName], { method: "DELETE" });
            }
        }
    }

    async function persist(state, recensementId) {
        var section = state.dossier.sections.eau;
        await syncSimpleItems(recensementId, "/eau/ouvrages-eau/", section.ouvrageItems || [], "type_ouvrage_id", "nombre");
        await syncSimpleItems(recensementId, "/eau/irrigation/", section.irrigationItems || [], "mode_irrigation_id", "surface");

        var intrants = section.intrants || {};
        var hasIntrants = getIntrantKeys().some(function (key) { return intrants[key] === true; });
        var rows = await Api.request("/eau/intrants/?recensement_id=" + recensementId);
        var existing = (Array.isArray(rows) ? rows : [])[0];

        if (hasIntrants) {
            var body = { recensement_id: recensementId };
            var keys = getIntrantKeys();
            for (var i = 0; i < keys.length; i += 1) {
                body[keys[i]] = !!intrants[keys[i]];
            }
            try {
                await Api.request("/eau/intrants/" + recensementId, { method: "PUT", silent: true, body: body });
            } catch (err2) {
                if (err2 && err2.status !== 404) throw err2;
                await Api.request("/eau/intrants/", { method: "POST", body: body });
            }
        } else if (existing) {
            await Api.request("/eau/intrants/" + recensementId, { method: "DELETE" });
        }
    }

    async function loadExisting(state, recensementId) {
        await ensureRefs(state);
        try {
            var results = await Promise.all([
                Api.request("/eau/ouvrages-eau/?recensement_id=" + recensementId),
                Api.request("/eau/irrigation/?recensement_id=" + recensementId),
                Api.request("/eau/intrants/?recensement_id=" + recensementId)
            ]);

            state.dossier.sections.eau.ouvrageItems = (Array.isArray(results[0]) ? results[0] : []).map(function (x) {
                return { type_ouvrage_id: x.type_ouvrage_id, nombre: x.nombre };
            });
            state.dossier.sections.eau.irrigationItems = (Array.isArray(results[1]) ? results[1] : []).map(function (x) {
                return { mode_irrigation_id: x.mode_irrigation_id, surface: x.surface };
            });
            var intrant = (Array.isArray(results[2]) ? results[2] : [])[0];
            var intrantsMap = {};
            getIntrantKeys().forEach(function (key) {
                intrantsMap[key] = intrant ? !!intrant[key] : false;
            });
            state.dossier.sections.eau.intrants = intrantsMap;
        } catch (err) {
            console.error("[wizard-eau] loadExisting error:", err);
        }
    }

    function evaluate(state) {
        var section = state.dossier.sections.eau;
        var count = (section.ouvrageItems || []).length + (section.irrigationItems || []).length;
        var hasIntrants = getIntrantKeys().some(function (key) { return !!(section.intrants || {})[key]; });
        return (count > 0 || hasIntrants) ? "completed" : "empty";
    }

    window.WizardSections = window.WizardSections || {};
    window.WizardSections.eau = {
        render: render,
        bind: bind,
        collect: collect,
        persist: persist,
        loadExisting: loadExisting,
        evaluate: evaluate
    };
})();