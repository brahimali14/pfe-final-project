(function () {
    function esc(value) {
        return String(value == null ? '' : value)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    function labelOf(field) {
        if (window.I18n && typeof window.I18n.resolveFieldLabel === 'function') {
            return window.I18n.resolveFieldLabel(field.name, field.label);
        }
        if (window.resolveFieldLabel) {
            return window.resolveFieldLabel(field.name, field.label);
        }
        return field.label || field.name;
    }

    function toBool(value) {
        return value === true || value === 'true' || value === 1 || value === '1';
    }

    function getLabel(row, field) {
        if (!row) return '';
        if (field.optionLabel && row[field.optionLabel] != null) return row[field.optionLabel];
        return row.nom_fr || row.nom_ar || row.name || row.libelle || row.code || row.id || '';
    }

    async function loadOptions(field) {
        if (field.type === 'multiselect-static') return field.options || [];
        if (!field.optionsEndpoint) return [];
        var data = await Api.request(field.optionsEndpoint, {
            method: 'GET',
            auth: field.auth !== false,
            silent: true,
        });
        var rows = Array.isArray(data) ? data : (Array.isArray(data && data.items) ? data.items : []);
        return rows.map(function (r) {
            return {
                value: r[field.optionValue || 'id'],
                label: getLabel(r, field),
            };
        });
    }

    function fieldToHtml(field, value, options) {
        var id = 'f_' + field.name;
        var label = esc(labelOf(field));
        var required = field.required ? ' required' : '';
        var placeholder = field.placeholder ? (' placeholder="' + field.placeholder + '"') : '';
        var min = field.min != null ? (' min="' + field.min + '"') : '';
        var max = field.max != null ? (' max="' + field.max + '"') : '';
        var step = field.step != null ? (' step="' + field.step + '"') : '';
        var minLength = field.minLength != null ? (' minlength="' + field.minLength + '"') : '';
        var maxLength = field.maxLength != null ? (' maxlength="' + field.maxLength + '"') : '';
        var pattern = field.pattern ? (' pattern="' + field.pattern + '"') : '';

        if (field.type === 'checkbox') {
            var checked = toBool(value) ? ' checked' : '';
            return '<div class="form-field"><input id="' + id + '" type="checkbox"' + checked + '><label for="' + id + '"> ' + label + '</label></div>';
        }

        if (field.type === 'select' || field.type === 'multiselect' || field.type === 'multiselect-static') {
            var multiple = (field.type === 'multiselect' || field.type === 'multiselect-static') ? ' multiple' : '';
            var selectedSet = new Set(Array.isArray(value) ? value.map(String) : [String(value == null ? '' : value)]);
            var opts = ['<option value="">--</option>'].concat((options || []).map(function (opt) {
                var selected = selectedSet.has(String(opt.value)) ? ' selected' : '';
                return '<option value="' + String(opt.value) + '"' + selected + '>' + String(opt.label) + '</option>';
            }));
            return '<div class="form-field"><label for="' + id + '">' + label + '</label><select id="' + id + '" class="app-input app-select"' + required + multiple + '>' + opts.join('') + '</select></div>';
        }

        var type = field.type || 'text';
        var normalized = value == null ? '' : value;
        return '<div class="form-field"><label for="' + id + '">' + label + '</label><input id="' + id + '" type="' + type + '" class="app-input" value="' + String(normalized).replace(/"/g, '&quot;') + '"' + required + placeholder + min + max + step + minLength + maxLength + pattern + '></div>';
    }

    async function renderForm(container, schema, values) {
        var optionsMap = {};
        for (var i = 0; i < schema.fields.length; i += 1) {
            var field = schema.fields[i];
            if (field.type === 'select' || field.type === 'multiselect' || field.type === 'multiselect-static') {
                optionsMap[field.name] = await loadOptions(field);
            }
        }

        container.innerHTML = schema.fields.map(function (f) {
            return fieldToHtml(f, values ? values[f.name] : null, optionsMap[f.name]);
        }).join('');
        return optionsMap;
    }

    function collectValues(schema) {
        var data = {};
        schema.fields.forEach(function (f) {
            var el = document.getElementById('f_' + f.name);
            if (!el) return;
            if (f.type === 'checkbox') {
                data[f.name] = !!el.checked;
                return;
            }
            if (f.type === 'multiselect' || f.type === 'multiselect-static') {
                if (f.type === 'multiselect-static') {
                    data[f.name] = Array.from(el.selectedOptions)
                        .map(function (o) { return String(o.value || '').trim(); })
                        .filter(Boolean);
                    return;
                }
                data[f.name] = Array.from(el.selectedOptions).map(function (o) { return Number(o.value); }).filter(Boolean);
                return;
            }
            var value = (el.value || '').trim();
            if (value === '') {
                data[f.name] = null;
                return;
            }
            if (f.type === 'number') {
                data[f.name] = Number(value);
                return;
            }
            data[f.name] = value;
        });
        return data;
    }

    function validate(schema, data, mode) {
        var t = window.t || function (k) { return k; };
        var errors = [];

        function resolveValidators(field) {
            var validators = [];
            if (typeof field.customValidator === 'function') validators.push(field.customValidator);
            if (typeof field.validator === 'function') validators.push(field.validator);
            if (Array.isArray(field.validators)) {
                field.validators.forEach(function (entry) {
                    if (typeof entry === 'function') {
                        validators.push(entry);
                        return;
                    }
                    if (typeof entry === 'string' && window.CrudValidators && typeof window.CrudValidators[entry] === 'function') {
                        validators.push(window.CrudValidators[entry]);
                    }
                });
            }
            return validators;
        }

        function asNumber(value) {
            if (typeof value === 'number') return value;
            if (value == null || value === '') return null;
            var parsed = Number(value);
            return Number.isFinite(parsed) ? parsed : NaN;
        }

        function addCustomValidatorErrors(field, value, allData) {
            var validators = resolveValidators(field);
            validators.forEach(function (validator) {
                var result = validator({
                    value: value,
                    field: field,
                    data: allData,
                    mode: mode,
                    t: t,
                });

                if (result === true || result == null) return;
                if (result === false) {
                    errors.push(t('generic_error') + ': ' + labelOf(field));
                    return;
                }
                if (typeof result === 'string') {
                    errors.push(result);
                    return;
                }
                if (typeof result === 'object' && result.key) {
                    var message = t(result.key);
                    if (result.params) {
                        Object.keys(result.params).forEach(function (paramKey) {
                            message = message.replace('%' + paramKey, result.params[paramKey]);
                        });
                    }
                    errors.push(labelOf(field) + ' ' + message);
                }
            });
        }

        schema.fields.forEach(function (f) {
            var val = data[f.name];
            if (f.required && (val == null || val === '' || (Array.isArray(val) && val.length === 0))) {
                errors.push(labelOf(f) + ' ' + t('validation_required'));
            }
            if ((mode === 'create' || val) && f.minLength && typeof val === 'string' && val.length > 0 && val.length < f.minLength) {
                errors.push(labelOf(f) + ' ' + t('validation_min_length').replace('%n', f.minLength));
            }
            if ((mode === 'create' || val) && f.maxLength && typeof val === 'string' && val.length > 0 && val.length > f.maxLength) {
                errors.push(labelOf(f) + ' ' + t('validation_max_length').replace('%n', f.maxLength));
            }
            if (f.type === 'email' && val && !/^\S+@\S+\.\S+$/.test(val)) {
                errors.push(t('validation_email_invalid') + ': ' + labelOf(f));
            }

            if ((mode === 'create' || val != null) && f.type === 'number' && val != null) {
                var n = asNumber(val);
                if (Number.isNaN(n)) {
                    errors.push(t('validation_number_invalid') + ': ' + labelOf(f));
                } else {
                    var minValue = f.minValue != null ? f.minValue : f.min;
                    var maxValue = f.maxValue != null ? f.maxValue : f.max;
                    if (minValue != null && n < Number(minValue)) {
                        errors.push(labelOf(f) + ' ' + t('validation_min_value').replace('%n', minValue));
                    }
                    if (maxValue != null && n > Number(maxValue)) {
                        errors.push(labelOf(f) + ' ' + t('validation_max_value').replace('%n', maxValue));
                    }
                }
            }

            if ((mode === 'create' || val) && f.pattern && typeof val === 'string' && val.length > 0) {
                var regex = null;
                try {
                    regex = (f.pattern instanceof RegExp) ? f.pattern : new RegExp(f.pattern);
                } catch (_) {
                    regex = null;
                }
                if (regex && !regex.test(val)) {
                    errors.push((f.patternMessage || t('validation_pattern_invalid')) + ': ' + labelOf(f));
                }
            }

            if (val != null && val !== '') {
                addCustomValidatorErrors(f, val, data);
            }
        });
        return errors;
    }

    window.CrudForm = {
        renderForm: renderForm,
        collectValues: collectValues,
        validate: validate,
    };
})();