/**
 * wizard-crud-utils.js
 * 
 * Utilitaire générique et réutilisable pour implémenter un pattern CRUD
 * dans les sections du wizard de recensement.
 * 
 * Chaque section utilise une liste d'items avec prise en charge de:
 * - Ajout d'items (modal/formulaire)
 * - Édition d'items existants
 * - Suppression d'items
 * - Génération de table dynamique
 * - API CRUD (POST, PUT, DELETE)
 */

(function () {
    function t(key) {
        return (window.I18n && typeof window.I18n.t === "function") ? window.I18n.t(key) : key;
    }

    /**
     * CrudManager: gère l'état et les opérations CRUD pour une section
     * 
     * @param {string} sectionName - nom unique de la section (ex: 'superficie')
     * @param {Object} config - configuration {"endpoint", "labels", "fields", "apiMap"}
     */
    function CrudManager(sectionName, config) {
        this.sectionName = sectionName;
        this.config = config;
        this.items = [];
        this.refData = {};
        this.editingItem = null;
        this.showForm = false;
        this.formErrors = [];
    }

    CrudManager.prototype.addItem = function (item) {
        if (!item) return;
        this.items.push(item);
    };

    CrudManager.prototype.updateItem = function (index, values) {
        if (index < 0 || index >= this.items.length) return;
        Object.assign(this.items[index], values);
    };

    CrudManager.prototype.removeItem = function (index) {
        if (index < 0 || index >= this.items.length) return;
        this.items.splice(index, 1);
    };

    CrudManager.prototype.startEdit = function (index) {
        if (index < 0 || index >= this.items.length) {
            this.editingItem = null;
        } else {
            this.editingItem = JSON.parse(JSON.stringify(this.items[index]));
            this.editingItem._index = index;
        }
        this.showForm = true;
        this.formErrors = [];
    };

    CrudManager.prototype.startAdd = function () {
        this.editingItem = null;
        this.showForm = true;
        this.formErrors = [];
    };

    CrudManager.prototype.cancelForm = function () {
        this.editingItem = null;
        this.showForm = false;
        this.formErrors = [];
    };

    CrudManager.prototype.getItemByKey = function (keyValues) {
        return this.items.find(function (item) {
            var match = true;
            for (var key in keyValues) {
                if (item[key] !== keyValues[key]) {
                    match = false;
                    break;
                }
            }
            return match;
        }) || null;
    };

    /**
     * Fonctions d'aide (utilities)
     */
    var CrudUtils = {
        esc: function (value) {
            return String(value == null ? "" : value)
                .replace(/&/g, "&amp;")
                .replace(/</g, "&lt;")
                .replace(/>/g, "&gt;")
                .replace(/\"/g, "&quot;");
        },

        toInt: function (value) {
            if (value === "" || value == null) return null;
            var n = parseInt(value, 10);
            return Number.isFinite(n) ? n : null;
        },

        toNum: function (value) {
            if (value === "" || value == null) return null;
            var n = parseFloat(value);
            return Number.isFinite(n) ? n : null;
        },

        /**
         * Rend une table CRUD avec liste d'items
         * @param {Array} items
         * @param {Array} columns - [{label, key, type: 'string|number|select'}]
         * @param {Object} refData - données de référence pour selects
         * @param {Function} onEdit
         * @param {Function} onDelete
         */
        renderTable: function (items, columns, refData, onEdit, onDelete) {
            if (!items || items.length === 0) {
                return "<div class='crud-empty-state'>" + t("no_record") + "</div>";
            }

            var rows = items.map(function (item, idx) {
                var cells = columns.map(function (col) {
                    var val = item[col.key];
                    var display = val;

                    if (col.type === "select" && col.refKey && refData[col.refKey]) {
                        var ref = refData[col.refKey].find(function (r) { return r.id === val; });
                        display = ref ? (ref.nom_fr || ref.nom_ar || ref.id) : val;
                    }

                    return "<td>" + CrudUtils.esc(display) + "</td>";
                }).join("");

                var actionsHtml = ""
                    + "<td class='crud-actions'>"
                    + "<button class='crud-button crud-edit-btn' data-index='" + idx + "'>" + t("edit") + "</button>"
                    + "<button class='crud-button crud-delete-btn' data-index='" + idx + "'>" + t("delete") + "</button>"
                    + "</td>";

                return "<tr>" + cells + actionsHtml + "</tr>";
            }).join("");

            var headers = columns.map(function (col) {
                return "<th>" + CrudUtils.esc(col.label) + "</th>";
            }).join("");
            headers += "<th>" + t("actions") + "</th>";

            return ""
                + "<div class='table-shell'>"
                + "<table class='data-table crud-table'>"
                + "<thead><tr>" + headers + "</tr></thead>"
                + "<tbody>" + rows + "</tbody>"
                + "</table>"
                + "</div>";
        },

        /**
         * Rend un formulaire CRUD (ajout/édition)
         * @param {Object|null} item - null pour ajouter, sinon item en édition
         * @param {Array} fields - [{label, key, type: 'text|number|select', refKey, required}]
         * @param {Object} refData - données de référence
         * @param {Array} errors - messages d'erreur
         */
        renderForm: function (item, fields, refData, errors) {
            var title = item ? t("edit") : t("add");
            var fieldHtml = fields.map(function (field) {
                var val = item ? (item[field.key] || "") : "";
                var fieldId = "crud-field-" + field.key;
                var requiredAttr = field.required ? " required" : "";
                var input = "";

                if (field.type === "number") {
                    input = "<input id='" + fieldId + "' class='app-input' type='number' min='0' step='" + (field.step || "1") + "' value='" + CrudUtils.esc(val) + "'" + requiredAttr + ">";
                } else if (field.type === "select" && field.refKey && refData[field.refKey]) {
                    var options = refData[field.refKey].map(function (ref) {
                        var selected = ref.id === val ? " selected" : "";
                        return "<option value='" + ref.id + "'" + selected + ">" + CrudUtils.esc(ref.nom_fr || ref.nom_ar || ref.id) + "</option>";
                    }).join("");
                    input = "<select id='" + fieldId + "' class='app-input'" + requiredAttr + "><option value=''>-- " + t("choose") + " --</option>" + options + "</select>";
                } else {
                    input = "<input id='" + fieldId + "' class='app-input' type='text' value='" + CrudUtils.esc(val) + "'" + requiredAttr + ">";
                }

                return ""
                    + "<div class='form-field'>"
                    + "<label for='" + fieldId + "'>" + CrudUtils.esc(field.label) + (field.required ? " *" : "") + "</label>"
                    + input
                    + "</div>";
            }).join("");

            var errorHtml = errors.length > 0
                ? "<div class='crud-errors'><ul>" + errors.map(function (e) { return "<li>" + CrudUtils.esc(e) + "</li>"; }).join("") + "</ul></div>"
                : "";

            return ""
                + "<div class='crud-modal-overlay'>"
                + "<div class='crud-modal'>"
                + "<h3 style='margin-top:0;'>" + title + "</h3>"
                + errorHtml
                + "<div class='wizard-filters-grid'>"
                + fieldHtml
                + "</div>"
                + "<div class='crud-form-actions' style='margin-top:12px;'>"
                + "<button id='crud-form-submit' class='app-btn app-btn-primary'>" + t("save") + "</button>"
                + "<button id='crud-form-cancel' class='app-btn app-btn-muted'>" + t("cancel") + "</button>"
                + "</div>"
                + "</div>"
                + "</div>";
        }
    };

    // Export
    window.WizardCrudUtils = CrudUtils;
    window.CrudManager = CrudManager;
})();
