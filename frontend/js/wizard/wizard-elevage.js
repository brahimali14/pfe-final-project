(function () {
    function t(key) {
        return (window.I18n && typeof window.I18n.t === "function") ? window.I18n.t(key) : key;
    }

    function showWarning(message) {
        if (window.UI && typeof window.UI.showToast === "function") {
            window.UI.showToast(message, "warning");
            return;
        }
        console.warn("[wizard-elevage]", message);
    }

    function toInt(value) {
        if (value === "" || value == null) return null;
        var n = parseInt(value, 10);
        return Number.isFinite(n) ? n : null;
    }

    async function ensureRefs(state) {
        var section = state.dossier.sections.elevage;
        if (!section.typeAnimals) {
            var ta = await Api.request("/type_animals/");
            section.typeAnimals = Array.isArray(ta) ? ta : [];
        }
        if (!section.categorieBovins) {
            var cb = await Api.request("/categorie_bovins/");
            section.categorieBovins = Array.isArray(cb) ? cb : [];
        }
        if (!section.typeAvicultures) {
            var tav = await Api.request("/type_avicultures/");
            section.typeAvicultures = Array.isArray(tav) ? tav : [];
        }
        if (!section.typeRuches) {
            var tr = await Api.request("/type_ruches/");
            section.typeRuches = Array.isArray(tr) ? tr : [];
        }
        if (!Array.isArray(section.cheptelItems)) section.cheptelItems = [];
        if (!Array.isArray(section.bovinItems)) section.bovinItems = [];
        if (!Array.isArray(section.avicultureItems)) section.avicultureItems = [];
        if (!Array.isArray(section.apicultureItems)) section.apicultureItems = [];
        if (section.editingSection === undefined) section.editingSection = null;
        if (section.editingItem === undefined) section.editingItem = null;
    }

    function getConfig(sectionName, section) {
        return {
            cheptelItems: {
                title: t("wizard_livestock"),
                refs: section.typeAnimals || [],
                idKey: "animal_type_id",
                endpoint: "/cheptel/",
                columns: [
                    { key: "nombre_total", label: t("total") },
                    { key: "nb_femelle", label: t("wizard_females") }
                ]
            },
            bovinItems: {
                title: t("wizard_bovines"),
                refs: section.categorieBovins || [],
                idKey: "categorie_bovin_id",
                endpoint: "/cheptel/bovins/",
                columns: [
                    { key: "nombre", label: t("number") }
                ]
            },
            avicultureItems: {
                title: t("wizard_poultry"),
                refs: section.typeAvicultures || [],
                idKey: "type_aviculture_id",
                endpoint: "/cheptel/aviculture/",
                columns: [
                    { key: "nb_ponte", label: t("wizard_poultry_eggs") },
                    { key: "nb_chaire", label: t("wizard_meat") }
                ]
            },
            apicultureItems: {
                title: t("wizard_beekeeping"),
                refs: section.typeRuches || [],
                idKey: "type_ruche_id",
                endpoint: "/cheptel/apiculture/",
                columns: [
                    { key: "nb_ruches_total", label: t("total") },
                    { key: "nb_ruches_pleine", label: t("wizard_full_hives") }
                ]
            }
        }[sectionName];
    }

    function renderTable(section, itemsKey) {
        var config = getConfig(itemsKey, section);
        var items = section[itemsKey] || [];
        var html = "<h4>" + config.title + "</h4>";

        if (!items.length) {
            html += "<div class='crud-empty-state'>" + t("no_record") + "</div>";
        } else {
            var rows = items.map(function (item, idx) {
                var ref = config.refs.find(function (entry) { return entry.id === item[config.idKey]; }) || {};
                var cells = "<td>" + WizardCrudUtils.esc(ref.nom_fr || ref.nom_ar || item[config.idKey]) + "</td>";
                for (var i = 0; i < config.columns.length; i += 1) {
                    var column = config.columns[i];
                    cells += "<td>" + WizardCrudUtils.esc(item[column.key] == null ? "" : item[column.key]) + "</td>";
                }
                cells += "<td class='crud-actions'>"
                    + "<button class='crud-button crud-edit-btn' data-action='edit' data-section='" + itemsKey + "' data-idx='" + idx + "'>" + t("edit") + "</button>"
                    + "<button class='crud-button crud-delete-btn' data-action='delete' data-section='" + itemsKey + "' data-idx='" + idx + "'>" + t("delete") + "</button>"
                    + "</td>";
                return "<tr>" + cells + "</tr>";
            }).join("");
            var headers = "<th>" + t("type") + "</th>";
            for (var j = 0; j < config.columns.length; j += 1) {
                headers += "<th>" + config.columns[j].label + "</th>";
            }
            headers += "<th>" + t("actions") + "</th>";
            html += "<div class='table-shell'><table class='data-table crud-table'><thead><tr>" + headers + "</tr></thead><tbody>" + rows + "</tbody></table></div>";
        }

        html += "<button class='crud-add-button' data-action='add' data-section='" + itemsKey + "'>+ " + t("add") + "</button>";
        return html;
    }

    function renderModal(section) {
        if (!section.editingSection) {
            return "";
        }

        var config = getConfig(section.editingSection, section);
        if (!config) {
            section.editingSection = null;
            section.editingItem = null;
            return "";
        }
        var item = section.editingItem || {};
        var options = config.refs.map(function (entry) {
            var selected = entry.id === item[config.idKey] ? " selected" : "";
            return "<option value='" + entry.id + "'" + selected + ">" + WizardCrudUtils.esc(entry.nom_fr || entry.nom_ar || entry.id) + "</option>";
        }).join("");

        var fields = "<div class='form-field'><label>" + t("type") + "</label><select id='elevage-type' class='app-input'><option value=''>-- " + t("choose") + " --</option>" + options + "</select></div>";
        for (var i = 0; i < config.columns.length; i += 1) {
            var column = config.columns[i];
            fields += "<div class='form-field'><label>" + column.label + "</label><input id='elevage-" + column.key + "' class='app-input' type='number' min='0' value='" + WizardCrudUtils.esc(item[column.key] == null ? "" : item[column.key]) + "'></div>";
        }

        return "<div class='crud-modal-overlay'><div class='crud-modal'><h3>" + (item._idx !== undefined ? (t("edit") + " ") : (t("add") + " ")) + config.title.toLowerCase() + "</h3><div class='wizard-filters-grid'>" + fields + "</div><div class='crud-form-actions'><button id='elevage-save' class='app-btn app-btn-primary'>" + t("save") + "</button><button id='elevage-cancel' class='app-btn app-btn-muted'>" + t("cancel") + "</button></div></div></div>";
    }

    function render(state) {
        var section = state.dossier.sections.elevage || {};

        if (!((section.typeAnimals || []).length) && !((section.categorieBovins || []).length)) {
            return "<div class='table-state-cell'>" + t("wizard_loading_elevage_refs") + "</div>";
        }

        return ""
            + renderTable(section, "cheptelItems")
            + renderTable(section, "bovinItems")
            + renderTable(section, "avicultureItems")
            + renderTable(section, "apicultureItems")
            + renderModal(section);
    }

    function bind(state, markDirty) {
        var section = state.dossier.sections.elevage || {};
        var needsRefresh = !((section.typeAnimals || []).length);

        ensureRefs(state).then(function () {
            if (needsRefresh && window.CensusWizardCore && typeof window.CensusWizardCore.goTo === "function") {
                window.CensusWizardCore.goTo(window.CensusWizardCore.state.currentIndex);
            }
        }).catch(function (err) {
            console.error("[wizard-elevage] ensureRefs error:", err);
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

        var saveBtn = document.getElementById("elevage-save");
        if (saveBtn) {
            saveBtn.addEventListener("click", function (e) {
                e.preventDefault();
                var config = getConfig(section.editingSection, section);
                var typeId = toInt(document.getElementById("elevage-type").value);
                if (!config || !typeId) {
                    showWarning(t("wizard_select_type"));
                    return;
                }

                var newItem = {};
                var hasValue = false;
                newItem[config.idKey] = typeId;
                for (var i = 0; i < config.columns.length; i += 1) {
                    var column = config.columns[i];
                    newItem[column.key] = toInt(document.getElementById("elevage-" + column.key).value);
                    hasValue = hasValue || newItem[column.key] != null;
                }
                if (!hasValue) {
                    showWarning(t("wizard_enter_one_value"));
                    return;
                }

                var items = section[section.editingSection] || [];
                var currentIdx = section.editingItem && section.editingItem._idx !== undefined ? section.editingItem._idx : -1;
                var duplicateIdx = items.findIndex(function (row, idx) {
                    return idx !== currentIdx && row[config.idKey] === typeId;
                });
                if (duplicateIdx !== -1) {
                    showWarning(t("duplicate_type_exists"));
                    return;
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

        var cancelBtn = document.getElementById("elevage-cancel");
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

    async function syncItems(recensementId, section, itemsKey) {
        var config = getConfig(itemsKey, section);
        var items = section[itemsKey] || [];
        var rows = await Api.request(config.endpoint + "?recensement_id=" + recensementId);
        var existing = (Array.isArray(rows) ? rows : []);

        for (var i = 0; i < items.length; i += 1) {
            var item = items[i];
            var body = {};
            for (var j = 0; j < config.columns.length; j += 1) {
                body[config.columns[j].key] = item[config.columns[j].key];
            }
            try {
                await Api.request(config.endpoint + recensementId + "/" + item[config.idKey], { method: "PUT", silent: true, body: body });
            } catch (err) {
                if (err && err.status !== 404) throw err;
                body.recensement_id = recensementId;
                body[config.idKey] = item[config.idKey];
                await Api.request(config.endpoint, { method: "POST", body: body });
            }
        }

        for (var k = 0; k < existing.length; k += 1) {
            var row = existing[k];
            var keep = items.some(function (item) {
                return item[config.idKey] === row[config.idKey];
            });
            if (!keep) {
                await Api.request(config.endpoint + recensementId + "/" + row[config.idKey], { method: "DELETE" });
            }
        }
    }

    async function persist(state, recensementId) {
        var section = state.dossier.sections.elevage;
        await syncItems(recensementId, section, "cheptelItems");
        await syncItems(recensementId, section, "bovinItems");
        await syncItems(recensementId, section, "avicultureItems");
        await syncItems(recensementId, section, "apicultureItems");
    }

    async function loadExisting(state, recensementId) {
        await ensureRefs(state);
        try {
            var results = await Promise.all([
                Api.request("/cheptel/?recensement_id=" + recensementId),
                Api.request("/cheptel/bovins/?recensement_id=" + recensementId),
                Api.request("/cheptel/aviculture/?recensement_id=" + recensementId),
                Api.request("/cheptel/apiculture/?recensement_id=" + recensementId)
            ]);

            state.dossier.sections.elevage.cheptelItems = (Array.isArray(results[0]) ? results[0] : []).map(function (x) {
                return { animal_type_id: x.animal_type_id, nombre_total: x.nombre_total, nb_femelle: x.nb_femelle };
            });
            state.dossier.sections.elevage.bovinItems = (Array.isArray(results[1]) ? results[1] : []).map(function (x) {
                return { categorie_bovin_id: x.categorie_bovin_id, nombre: x.nombre };
            });
            state.dossier.sections.elevage.avicultureItems = (Array.isArray(results[2]) ? results[2] : []).map(function (x) {
                return { type_aviculture_id: x.type_aviculture_id, nb_ponte: x.nb_ponte, nb_chaire: x.nb_chaire };
            });
            state.dossier.sections.elevage.apicultureItems = (Array.isArray(results[3]) ? results[3] : []).map(function (x) {
                return { type_ruche_id: x.type_ruche_id, nb_ruches_total: x.nb_ruches_total, nb_ruches_pleine: x.nb_ruches_pleine };
            });
        } catch (err) {
            console.error("[wizard-elevage] loadExisting error:", err);
        }
    }

    function evaluate(state) {
        var section = state.dossier.sections.elevage;
        var count = (section.cheptelItems || []).length + (section.bovinItems || []).length + (section.avicultureItems || []).length + (section.apicultureItems || []).length;
        return count > 0 ? "completed" : "empty";
    }

    window.WizardSections = window.WizardSections || {};
    window.WizardSections.elevage = {
        render: render,
        bind: bind,
        collect: collect,
        persist: persist,
        loadExisting: loadExisting,
        evaluate: evaluate
    };
})();