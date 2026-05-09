/* recensement-report.js — v2 — full i18n + FK resolution */
(function () {
    'use strict';

    var STYLE_ID = 'recensement-report-style';

    // ─── Intrant boolean → i18n key map ────────────────────────────────────
    var INTRANT_LABEL_KEYS = {
        semences_selectionnees:   'wizard_intrant_selected_seeds',
        semences_certifiees:      'wizard_intrant_certified_seeds',
        bio:                      'wizard_intrant_bio',
        semences_ferme:           'wizard_intrant_farm_seeds',
        engrais_azotes:           'wizard_intrant_nitrogen_fertilizer',
        engrais_phosphates:       'wizard_intrant_phosphate_fertilizer',
        engrais_mineraux:         'wizard_intrant_mineral_fertilizer',
        fumier_organique:         'wizard_intrant_organic_manure',
        produits_phytosanitaires: 'wizard_intrant_phytosanitary'
    };

    // ─── Field key → best i18n lookup key ──────────────────────────────────
    var FIELD_REMAP = {
        type:                  'type',
        nombre:                'number',
        nb:                    'number',
        surface:               'surface',
        surface_sec:           'wizard_surface_sec',
        surface_irrigue:       'wizard_surface_irrigue',
        surface_intercalaire:  'wizard_intercrop_ha',
        nombre_total:          'total',
        nb_femelle:            'wizard_females',
        nb_ponte:              'wizard_poultry_eggs',
        nb_chaire:             'wizard_meat',
        nb_ruches_total:       'total',
        nb_ruches_pleine:      'wizard_full_hives',
        nb_personnes:          'wizard_people_count',
        nb_adultes:            'wizard_adults_count',
        nb_enfants:            'wizard_children_count',
        travail:               'wizard_work',
        sexe:                  'sex',
        temps:                 'wizard_time',
        work:                  'wizard_work',
        sex:                   'sex',
        time:                  'wizard_time',
        campagne:              'campaign',
        exploitation:          'wizard_exploitation_label',
        statut:                'dossier_status',
        date_recensement:      'wizard_date',
        wilaya:                'wilaya_id',
        commune:               'commune_id',
        recenseur:             'recenseur',
        controleur:            'controleur',
        dossier_id:            'dossier_id'
    };

    var TRANSIENT_KEYS = new Set([
        'editingSection',
        'editingItem',
        'typeOuvrages',
        'modeIrrigations',
        'typeFinancements',
        'typeCredits',
        'typeSoutiens',
        'typeAssurances',
        'typeBatiments',
        'typeMateriels',
        'typeTravails',
        'sexes',
        'typeTempsTravails',
        'typeCultures',
        'typeArbres',
        'typeAnimaux',
        'categorieBovins',
        'typeAvicultures',
        'typeRuches',
        'typeEcoulements',
        'typeMarches',
        'typeOrganisations',
        'typeEtablissements'
    ]);

    function t(key, fallback) {
        if (window.I18n && typeof window.I18n.t === 'function') {
            var translated = window.I18n.t(key);
            if (translated && translated !== key) return translated;
        }
        return (fallback !== undefined && fallback !== null) ? fallback : key;
    }

    function currentLang() {
        return (window.I18n && typeof window.I18n.getLanguage === 'function')
            ? window.I18n.getLanguage()
            : (localStorage.getItem('lang') || 'fr');
    }

    // Uses FIELD_REMAP → i18n chain → prettifyKey
    function fieldLabel(key) {
        if (!key) return '';
        var remap = FIELD_REMAP[key];
        if (remap) {
            // Use FIELD_LABELS for field-scoped keys (via resolveFieldLabel)
            if (window.I18n && typeof window.I18n.resolveFieldLabel === 'function') {
                var rf = window.I18n.resolveFieldLabel(remap, null);
                if (rf && rf !== remap) return rf;
            }
            var rt = t(remap, null);
            if (rt && rt !== remap) return rt;
        }
        // wizard_ prefix search
        var wk = 'wizard_' + key;
        var wt = t(wk, null);
        if (wt && wt !== wk) return wt;
        // direct
        var dt = t(key, null);
        if (dt && dt !== key) return dt;
        // FIELD_LABELS
        if (window.I18n && typeof window.I18n.resolveFieldLabel === 'function') {
            var fl = window.I18n.resolveFieldLabel(key, null);
            if (fl && fl !== key) return fl;
        }
        return prettifyKey(key);
    }

    function resolveBoolean(val, lang) {
        var l = lang || currentLang();
        if (val === true || val === 1 || val === 'true') {
            return l === 'ar' ? 'نعم' : 'Oui';
        }
        return l === 'ar' ? 'لا' : 'Non';
    }

    function normalizeList(data) {
        if (Array.isArray(data)) return data;
        if (data && Array.isArray(data.items)) return data.items;
        if (data && Array.isArray(data.data)) return data.data;
        return [];
    }

    function makeLookup(arr) {
        var m = new Map();
        normalizeList(arr).forEach(function (item) {
            if (item && item.id != null) m.set(Number(item.id), item);
        });
        return m;
    }

    function resolveRef(lookup, id, lang) {
        if (id == null || id === '') return '—';
        var item = lookup ? lookup.get(Number(id)) : null;
        if (!item) return String(id);
        var l = lang || currentLang();
        if (l === 'ar') {
            return item.nom_ar || item.libelle_ar || item.nom_fr || item.libelle_fr || item.nom || String(id);
        }
        return item.nom_fr || item.libelle_fr || item.nom_ar || item.libelle_ar || item.nom || String(id);
    }

    // Returns string[] of resolved names (for chip-list sections)
    function resolveToChips(items, lookup, idKey, lang) {
        return normalizeList(items).map(function (row) {
            return resolveRef(lookup, row[idKey], lang || currentLang());
        }).filter(function (n) { return n && n !== '—'; });
    }

    // Returns [{type: resolvedName, field1: val, ...}]
    function resolveTypedRows(items, lookup, idKey, extraFields, lang) {
        var l = lang || currentLang();
        return normalizeList(items).map(function (row) {
            var out = { type: resolveRef(lookup, row[idKey], l) };
            (extraFields || []).forEach(function (k) {
                if (row[k] !== undefined) out[k] = row[k];
            });
            return out;
        });
    }

    function esc(value) {
        return String(value == null ? '' : value)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    function formatDate(value) {
        if (!value) return '—';
        if (window.I18nFormatters && typeof window.I18nFormatters.formatDate === 'function') {
            return window.I18nFormatters.formatDate(value, { empty: '—' });
        }
        var d = new Date(value);
        if (Number.isNaN(d.getTime())) return String(value).slice(0, 10);
        var lang = window.I18n && typeof window.I18n.getLanguage === 'function'
            ? window.I18n.getLanguage()
            : 'fr';
        return d.toLocaleDateString(lang === 'ar' ? 'ar-DZ' : 'fr-FR');
    }

    function formatNumber(value) {
        if (value == null || value === '') return '—';
        var n = Number(value);
        if (!Number.isFinite(n)) return esc(value);
        var lang = window.I18n && typeof window.I18n.getLanguage === 'function'
            ? window.I18n.getLanguage()
            : 'fr';
        return n.toLocaleString(lang === 'ar' ? 'ar-DZ' : 'fr-FR');
    }

    function prettifyKey(key) {
        if (!key) return '';
        var cleaned = String(key)
            .replace(/_/g, ' ')
            .replace(/\bid\b/gi, 'ID')
            .trim();
        return cleaned.charAt(0).toUpperCase() + cleaned.slice(1);
    }

    function ensureStyles() {
        if (document.getElementById(STYLE_ID)) return;
        var style = document.createElement('style');
        style.id = STYLE_ID;
        style.textContent = ''
            + '.rec-report{display:flex;flex-direction:column;gap:14px;}'
            + '.rec-report-header{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;padding:12px 14px;border:1px solid #d0d5dd;border-radius:12px;background:#fff;}'
            + '.rec-report-title{margin:0;color:#1d2939;font-size:18px;font-weight:800;}'
            + '.rec-report-subtitle{margin:4px 0 0;color:#667085;font-size:12px;}'
            + '.rec-report-meta{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:8px;}'
            + '.rec-report-meta-item{background:#f8fafc;border:1px solid #eaecf0;border-radius:10px;padding:8px 10px;}'
            + '.rec-report-meta-label{display:block;color:#667085;font-size:11px;font-weight:700;margin-bottom:2px;}'
            + '.rec-report-meta-value{color:#1d2939;font-size:13px;font-weight:600;word-break:break-word;}'
            + '.rec-report-actions{display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end;}'
            + '.rec-report-section{border:1px solid #eaecf0;border-radius:12px;background:#fff;padding:12px;}'
            + '.rec-report-section-title{margin:0 0 10px;color:#1d2939;font-size:15px;font-weight:800;}'
            + '.rec-report-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px;}'
            + '.rec-report-item{border:1px solid #f2f4f7;background:#fcfcfd;border-radius:10px;padding:8px 10px;}'
            + '.rec-report-item-label{display:block;color:#667085;font-size:11px;font-weight:700;margin-bottom:2px;}'
            + '.rec-report-item-value{color:#1d2939;font-size:13px;font-weight:600;word-break:break-word;}'
            + '.rec-report-table-wrap{overflow:auto;border:1px solid #eaecf0;border-radius:10px;}'
            + '.rec-report-table{width:100%;border-collapse:collapse;font-size:12px;background:#fff;}'
            + '.rec-report-table th,.rec-report-table td{padding:8px 10px;border-bottom:1px solid #f2f4f7;text-align:start;white-space:nowrap;}'
            + '.rec-report-table th{background:#f9fafb;color:#344054;font-weight:700;}'
            + '.rec-report-empty{padding:10px;border:1px dashed #d0d5dd;border-radius:10px;background:#fcfcfd;color:#667085;font-size:12px;}'
            + '.rec-report-subgroup{margin-top:10px;padding-top:10px;border-top:1px dashed #eaecf0;}'
            + '.rec-report-subgroup-title{margin:0 0 8px;font-size:13px;color:#344054;font-weight:700;}'
            + '.rec-report-chips{display:flex;flex-wrap:wrap;gap:6px;padding:4px 0;}'
            + '.rec-report-chip{background:#e8f5e9;color:#1a6b35;border:1px solid #a5d6a7;border-radius:20px;padding:3px 12px;font-size:12px;font-weight:600;}'
            + '.rec-report-checklist{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px;}'
            + '.rec-report-check-item{display:flex;align-items:center;gap:8px;border:1px solid #eaecf0;border-radius:10px;padding:8px 10px;background:#fff;}'
            + '.rec-report-check-icon{font-size:14px;line-height:1;min-width:16px;text-align:center;}'
            + '.rec-report-check-item.selected{border-color:#abefc6;background:#ecfdf3;}'
            + '.rec-report-check-item.selected .rec-report-check-icon{color:#067647;}'
            + '.rec-report-check-item.unselected .rec-report-check-icon{color:#98a2b3;}'
            + '.rec-report-check-label{font-size:12px;color:#1d2939;}'
            + '[dir="rtl"] .rec-report-actions{justify-content:flex-start;}'
            + '@media print{.rec-report-actions{display:none !important;}}';
        document.head.appendChild(style);
    }

    function sanitizeSectionData(value) {
        if (Array.isArray(value)) {
            return value.map(sanitizeSectionData);
        }
        if (value && typeof value === 'object') {
            var out = {};
            Object.keys(value).forEach(function (key) {
                if (TRANSIENT_KEYS.has(key)) return;
                if (key.charAt(0) === '_') return;
                out[key] = sanitizeSectionData(value[key]);
            });
            return out;
        }
        return value;
    }

    function renderPrimitiveGrid(value) {
        var keys = Object.keys(value || {});
        if (!keys.length) return '';
        return '<div class="rec-report-grid">' + keys.map(function (key) {
            var v = value[key];
            var label = fieldLabel(key);
            var rendered = (key.indexOf('date') !== -1 || key === 'date_recensement')
                ? formatDate(v)
                : (typeof v === 'number' ? formatNumber(v) : esc(v == null || v === '' ? '—' : v));
            return ''
                + '<div class="rec-report-item">'
                + '<span class="rec-report-item-label">' + esc(label) + '</span>'
                + '<span class="rec-report-item-value">' + rendered + '</span>'
                + '</div>';
        }).join('') + '</div>';
    }

    function tableColumns(items) {
        var cols = [];
        var seen = new Set();
        items.forEach(function (row) {
            if (!row || typeof row !== 'object' || Array.isArray(row)) return;
            Object.keys(row).forEach(function (key) {
                if (seen.has(key)) return;
                seen.add(key);
                cols.push(key);
            });
        });
        return cols;
    }

    function renderArrayTable(items) {
        var rows = Array.isArray(items) ? items : [];
        if (!rows.length) {
            return '<div class="rec-report-empty">' + esc(t('no_record', 'Aucune donnée')) + '</div>';
        }

        var primitiveRows = rows.filter(function (row) {
            return row && typeof row === 'object' && !Array.isArray(row);
        });

        if (!primitiveRows.length) {
            return '<div class="rec-report-empty">' + esc(t('no_record', 'Aucune donnée')) + '</div>';
        }

        var cols = tableColumns(primitiveRows);
        if (!cols.length) {
            return '<div class="rec-report-empty">' + esc(t('no_record', 'Aucune donnée')) + '</div>';
        }

        // Prioritize 'type' column first if it exists
        var orderedCols = [];
        if (cols.indexOf('type') !== -1) {
            orderedCols.push('type');
            cols = cols.filter(function (c) { return c !== 'type'; });
        }
        orderedCols = orderedCols.concat(cols);

        return ''
            + '<div class="rec-report-table-wrap">'
            + '<table class="rec-report-table">'
            + '<thead><tr>' + orderedCols.map(function (col) {
                return '<th>' + esc(fieldLabel(col)) + '</th>';
            }).join('') + '</tr></thead>'
            + '<tbody>' + primitiveRows.map(function (row) {
                return '<tr>' + orderedCols.map(function (col) {
                    var v = row[col];
                    var rendered = (col === 'type')
                        ? esc(v == null || v === '' ? '—' : v)
                        : ((col.indexOf('date') !== -1)
                            ? formatDate(v)
                            : (typeof v === 'number' ? formatNumber(v) : esc(v == null || v === '' ? '—' : v)));
                    return '<td>' + rendered + '</td>';
                }).join('') + '</tr>';
            }).join('') + '</tbody>'
            + '</table>'
            + '</div>';
    }

    function renderChipList(names) {
        var list = Array.isArray(names) ? names.filter(Boolean) : [];
        if (!list.length) {
            return '<div class="rec-report-empty">' + esc(t('no_record', 'Aucune donnée')) + '</div>';
        }
        return '<div class="rec-report-chips">'
            + list.map(function (name) {
                return '<span class="rec-report-chip">' + esc(name) + '</span>';
            }).join('')
            + '</div>';
    }

    function renderOptionChecklist(items) {
        var list = Array.isArray(items) ? items : [];
        if (!list.length) {
            return '<div class="rec-report-empty">' + esc(t('no_record', 'Aucune donnée')) + '</div>';
        }
        return '<div class="rec-report-checklist">'
            + list.map(function (item) {
                var selected = !!(item && item.selected);
                var label = item && item.label ? item.label : '—';
                return ''
                    + '<div class="rec-report-check-item ' + (selected ? 'selected' : 'unselected') + '">'
                    + '<span class="rec-report-check-icon">' + (selected ? '✓' : '○') + '</span>'
                    + '<span class="rec-report-check-label">' + esc(label) + '</span>'
                    + '</div>';
            }).join('')
            + '</div>';
    }

    function renderSectionBody(sectionData) {
        if (sectionData == null) {
            return '<div class="rec-report-empty">' + esc(t('no_record', 'Aucune donnée')) + '</div>';
        }
        if (sectionData && typeof sectionData === 'object' && sectionData.__type === 'checklist') {
            return renderOptionChecklist(sectionData.items);
        }
        // String arrays → chip list (used for FK-resolved type-only sections)
        if (Array.isArray(sectionData) && sectionData.length && sectionData.every(function (v) { return typeof v === 'string'; })) {
            return renderChipList(sectionData);
        }
        if (Array.isArray(sectionData)) {
            return renderArrayTable(sectionData);
        }
        if (typeof sectionData !== 'object' || sectionData === null) {
            return '<div class="rec-report-grid"><div class="rec-report-item"><span class="rec-report-item-value">' + esc(String(sectionData)) + '</span></div></div>';
        }

        // Object: split primitives and complex children
        var primitives = {};
        var complex = {};
        Object.keys(sectionData).forEach(function (key) {
            var field = sectionData[key];
            if (field == null || typeof field !== 'object') {
                primitives[key] = field;
                return;
            }
            if (Array.isArray(field) && field.length && typeof field[0] !== 'object') {
                primitives[key] = field.join(', ');
                return;
            }
            complex[key] = field;
        });

        var html = '';
        if (Object.keys(primitives).length) {
            html += renderPrimitiveGrid(primitives);
        }
        Object.keys(complex).forEach(function (key) {
            var subLabel = t('wizard_' + key, fieldLabel(key));
            var subData = complex[key];
            var subHtml = renderSectionBody(subData);
            html += '<div class="rec-report-subgroup">'
                + '<h5 class="rec-report-subgroup-title">' + esc(subLabel) + '</h5>'
                + subHtml
                + '</div>';
        });
        if (!html) {
            return '<div class="rec-report-empty">' + esc(t('no_record', 'Aucune donnée')) + '</div>';
        }
        return html;
    }

    // Render explicit key/value pairs for meta — always fully bilingual
    function renderMetaGrid(pairs) {
        if (!pairs || !pairs.length) return '';
        return '<div class="rec-report-meta">' + pairs.map(function (p) {
            return ''
                + '<div class="rec-report-meta-item">'
                + '<span class="rec-report-meta-label">' + esc(p.label) + '</span>'
                + '<span class="rec-report-meta-value">' + esc(p.value == null || p.value === '' ? '—' : p.value) + '</span>'
                + '</div>';
        }).join('') + '</div>';
    }

    function sectionTitles() {
        return {
            identification: t('wizard_section_identification', 'Identification'),
            superficies: t('wizard_section_superficies', 'Superficies'),
            cultures: t('wizard_section_cultures', 'Cultures'),
            elevage: t('wizard_section_elevage', 'Élevage'),
            equipements: t('wizard_section_equipements', 'Équipements'),
            eau: t('wizard_section_eau', 'Eau'),
            financement: t('wizard_section_financement', 'Financement'),
            assurances: t('wizard_section_assurances', 'Assurances'),
            environnement: t('wizard_section_environnement', 'Environnement'),
            validation: t('wizard_section_validation', 'Validation')
        };
    }

    function normalizeWizardState(state) {
        var dossier = (state && state.dossier) || {};
        var sections = (dossier.sections && typeof dossier.sections === 'object') ? dossier.sections : {};
        var normalized = {};
        Object.keys(sections).forEach(function (key) {
            normalized[key] = sanitizeSectionData(sections[key]);
        });

        return {
            meta: {
                recensement_id: state && state.recordId ? state.recordId : null,
                campagne_id: dossier.campagne_id,
                exploitation_id: dossier.exploitation_id,
                date_recensement: dossier.date_recensement,
                status_id: dossier.status_id
            },
            sections: normalized
        };
    }

    async function safeRequest(path, fallbackValue) {
        try {
            return await Api.request(path, { method: 'GET', silent: true });
        } catch (_) {
            return fallbackValue;
        }
    }

    // ─── Load all reference tables in parallel ──────────────────────────────
    async function loadAllRefs(exploitationId) {
        var results = await Promise.all([
            safeRequest('/type_superficies/', []),                        // 0
            safeRequest('/type_cultures/', []),                           // 1
            safeRequest('/type_arbres/', []),                             // 2
            safeRequest('/type_animals/', []),                            // 3
            safeRequest('/categorie_bovins/', []),                        // 4
            safeRequest('/type_avicultures/', []),                        // 5
            safeRequest('/type_ruches/', []),                             // 6
            safeRequest('/type_batiments/', []),                          // 7
            safeRequest('/type_materiels/', []),                          // 8
            safeRequest('/type_travails/', []),                           // 9
            safeRequest('/sexes/', []),                                   // 10
            safeRequest('/type_temps_travails/', []),                     // 11
            safeRequest('/type_ouvrage_eaus/', []),                       // 12
            safeRequest('/mode_irrigations/', []),                        // 13
            safeRequest('/type_financements/', []),                       // 14
            safeRequest('/type_credit_bancaires/', []),                   // 15
            safeRequest('/type_soutien_publics/', []),                    // 16
            safeRequest('/type_assurances_agricoles/', []),               // 17
            safeRequest('/type_ecoulements/', []),                        // 18
            safeRequest('/type_marches/', []),                            // 19
            safeRequest('/type_organisations_agricoles/', []),            // 20
            safeRequest('/type_etablissements_proximite/', []),           // 21
            (window.Api && Api.getCampagnes
                ? Api.getCampagnes().catch(function () { return []; })
                : safeRequest('/campagnes/', [])),                        // 22
            safeRequest('/recensement_statuss/', []),                     // 23
            (exploitationId && window.Api && Api.getExploitation
                ? Api.getExploitation(exploitationId).catch(function () { return null; })
                : Promise.resolve(null)),                                 // 24
            safeRequest('/wilayas/', [])                                  // 25
        ]);
        return {
            typeSuperficies:    results[0],
            typeCultures:       results[1],
            typeArbres:         results[2],
            typeAnimaux:        results[3],
            categorieBovins:    results[4],
            typeAvicultures:    results[5],
            typeRuches:         results[6],
            typeBatiments:      results[7],
            typeMateriels:      results[8],
            typeTravails:       results[9],
            sexes:              results[10],
            typeTemps:          results[11],
            typeOuvrages:       results[12],
            modeIrrigations:    results[13],
            typeFinancements:   results[14],
            typeCredits:        results[15],
            typeSoutiens:       results[16],
            typeAssurances:     results[17],
            typeEcoulements:    results[18],
            typeMarches:        results[19],
            typeOrganisations:  results[20],
            typeEtablissements: results[21],
            campagnes:          results[22],
            statuses:           results[23],
            exploitation:       results[24],
            wilayas:            results[25]
        };
    }

    // ─── Per-section FK resolvers — always pass currentLang() at render time ───

    function resolveSuperficies(items, refs, lang) {
        var lookup = makeLookup(refs.typeSuperficies);
        return resolveTypedRows(items, lookup, 'type_superficie_id',
            ['surface_sec', 'surface_irrigue'], lang);
    }

    function resolveCultures(items, refs, lang) {
        var lookup = makeLookup(refs.typeCultures);
        return resolveTypedRows(items, lookup, 'type_culture_id',
            ['surface_sec', 'surface_irrigue', 'surface_intercalaire'], lang);
    }

    function resolveArbres(items, refs, lang) {
        var lookup = makeLookup(refs.typeArbres);
        return resolveTypedRows(items, lookup, 'type_arbre_id', ['nombre'], lang);
    }

    function resolveCheptel(items, refs, lang) {
        var lookup = makeLookup(refs.typeAnimaux);
        return resolveTypedRows(items, lookup, 'animal_type_id',
            ['nombre_total', 'nb_femelle'], lang);
    }

    function resolveBovins(items, refs, lang) {
        var lookup = makeLookup(refs.categorieBovins);
        return resolveTypedRows(items, lookup, 'categorie_bovin_id', ['nombre'], lang);
    }

    function resolveAviculture(items, refs, lang) {
        var lookup = makeLookup(refs.typeAvicultures);
        return resolveTypedRows(items, lookup, 'type_aviculture_id',
            ['nb_ponte', 'nb_chaire'], lang);
    }

    function resolveApiculture(items, refs, lang) {
        var lookup = makeLookup(refs.typeRuches);
        return resolveTypedRows(items, lookup, 'type_ruche_id',
            ['nb_ruches_total', 'nb_ruches_pleine'], lang);
    }

    function resolveBatiments(items, refs, lang) {
        var lookup = makeLookup(refs.typeBatiments);
        return resolveTypedRows(items, lookup, 'type_batiment_id',
            ['nombre', 'surface'], lang);
    }

    function resolveMateriels(items, refs, lang) {
        var lookup = makeLookup(refs.typeMateriels);
        return resolveTypedRows(items, lookup, 'type_materiel_id', ['nombre'], lang);
    }

    function resolveMainOeuvre(items, refs, lang) {
        var travailLookup = makeLookup(refs.typeTravails);
        var sexeLookup    = makeLookup(refs.sexes);
        var tempsLookup   = makeLookup(refs.typeTemps);
        return normalizeList(items).map(function (row) {
            return {
                travail:     resolveRef(travailLookup, row.type_travail_id, lang),
                sexe:        resolveRef(sexeLookup, row.sexe_id, lang),
                temps:       resolveRef(tempsLookup, row.type_temps_id, lang),
                nb_personnes: row.nb != null ? row.nb : null
            };
        });
    }

    function resolveMenage(data, lang) {
        // menage-agricole may return a single object or an array
        var row = Array.isArray(data)
            ? (normalizeList(data)[0] || null)
            : (data && typeof data === 'object' ? data : null);
        if (!row) return null;
        return {
            nb_personnes: row.nb_personnes,
            nb_adultes:   row.nb_adultes,
            nb_enfants:   row.nb_enfants
        };
    }

    function resolveOuvrages(items, refs, lang) {
        var lookup = makeLookup(refs.typeOuvrages);
        return resolveTypedRows(items, lookup, 'type_ouvrage_id', ['nombre'], lang);
    }

    function resolveIrrigation(items, refs, lang) {
        var lookup = makeLookup(refs.modeIrrigations);
        return resolveTypedRows(items, lookup, 'mode_irrigation_id', ['surface'], lang);
    }

    function resolveIntrantsToChips(data, lang) {
        var l = lang || currentLang();
        var row = Array.isArray(data)
            ? (normalizeList(data)[0] || null)
            : (data && typeof data === 'object' ? data : null);
        if (!row) return [];
        return Object.keys(INTRANT_LABEL_KEYS).filter(function (field) {
            return row[field] === true || row[field] === 1 || row[field] === 'true';
        }).map(function (field) {
            return t(INTRANT_LABEL_KEYS[field], prettifyKey(field));
        });
    }

    function resolveIntrantsChecklist(data, lang) {
        var l = lang || currentLang();
        var row = Array.isArray(data)
            ? (normalizeList(data)[0] || null)
            : (data && typeof data === 'object' ? data : null);
        return {
            __type: 'checklist',
            items: Object.keys(INTRANT_LABEL_KEYS).map(function (field) {
                return {
                    label: t(INTRANT_LABEL_KEYS[field], prettifyKey(field)),
                    selected: !!(row && (row[field] === true || row[field] === 1 || row[field] === 'true'))
                };
            })
        };
    }

    function resolveChecklistSection(refList, selectedRows, idKey, lang) {
        var l = lang || currentLang();
        var options = normalizeList(refList);
        var selectedSet = new Set(normalizeList(selectedRows).map(function (row) {
            return Number(row[idKey]);
        }).filter(function (id) { return Number.isFinite(id); }));

        if (!options.length && !selectedSet.size) return null;

        var items = options.map(function (option) {
            var id = Number(option.id);
            var label = (l === 'ar')
                ? (option.nom_ar || option.libelle_ar || option.nom_fr || option.libelle_fr || option.nom || String(id))
                : (option.nom_fr || option.libelle_fr || option.nom_ar || option.libelle_ar || option.nom || String(id));
            return {
                label: label,
                selected: selectedSet.has(id)
            };
        });

        if (!items.length && selectedSet.size) {
            items = Array.from(selectedSet).map(function (id) {
                return { label: String(id), selected: true };
            });
        }

        return { __type: 'checklist', items: items };
    }

    function resolveChipsSection(items, lookup, idKey, lang) {
        var names = resolveToChips(items, lookup, idKey, lang);
        return names.length ? names : null;
    }

    // Resolve a string field (campagne_nom / exploitation_nom) from passed context
    // or from the loaded refs (campagnes lookup, exploitation object)
    function resolveMetaPairs(recensement, refs, context, lang) {
        var l = lang || currentLang();
        var campagneLookup = makeLookup(refs.campagnes);
        var statusLookup   = makeLookup(refs.statuses);
        var expl           = refs.exploitation;

        var campagneNom = (context && context.campaignName)
            || resolveRef(campagneLookup, recensement.campagne_id, l);

        var exploitationNom = (context && context.exploitationName)
            || (expl
                ? (l === 'ar' ? (expl.nom_ar || expl.nom_fr || expl.nom) : (expl.nom_fr || expl.nom_ar || expl.nom))
                : String(recensement.exploitation_id));

        var statutNom = resolveRef(statusLookup, recensement.status_id, l);

        return [
            { label: t('dossier_id', 'N° Dossier'),           value: recensement.id },
            { label: t('campaign', 'Campagne'),                value: campagneNom },
            { label: t('wizard_exploitation_label', 'Exploitation'), value: exploitationNom },
            { label: t('dossier_status', 'Statut'),            value: statutNom },
            { label: t('wizard_date', 'Date recensement'),     value: formatDate(recensement.date_recensement) }
        ];
    }

    // ─── resolve() — re-resolves raw data with the CURRENT language ──────────
    // Called both at initial render and on every lang-change event.
    function resolveReportData(raw) {
        var l = currentLang();
        var refs = raw._refs;
        var sectionResults = raw._sectionResults;
        var recensement = raw._recensement;
        var context = raw._context;

        var metaPairs = resolveMetaPairs(recensement, refs, context, l);

        var superficiesItems = resolveSuperficies(sectionResults[0], refs, l);
        var culturesItems    = resolveCultures(sectionResults[1], refs, l);
        var arbresItems      = resolveArbres(sectionResults[2], refs, l);
        var cheptelItems     = resolveCheptel(sectionResults[3], refs, l);
        var bovinsItems      = resolveBovins(sectionResults[4], refs, l);
        var avicultureItems  = resolveAviculture(sectionResults[5], refs, l);
        var apicultureItems  = resolveApiculture(sectionResults[6], refs, l);
        var batimentsItems   = resolveBatiments(sectionResults[7], refs, l);
        var materielsItems   = resolveMateriels(sectionResults[8], refs, l);
        var mainOeuvreItems  = resolveMainOeuvre(sectionResults[9], refs, l);
        var menageData       = resolveMenage(sectionResults[10], l);
        var ouvragesItems    = resolveOuvrages(sectionResults[11], refs, l);
        var irrigationItems  = resolveIrrigation(sectionResults[12], refs, l);
        var intrantsChecklist = resolveIntrantsChecklist(sectionResults[13], l);

        var finChecklist     = resolveChecklistSection(refs.typeFinancements, sectionResults[14], 'type_financement_id', l);
        var creditChecklist  = resolveChecklistSection(refs.typeCredits, sectionResults[15], 'type_credit_id', l);
        var soutienChecklist = resolveChecklistSection(refs.typeSoutiens, sectionResults[16], 'type_soutien_id', l);
        var assurChecklist   = resolveChecklistSection(refs.typeAssurances, sectionResults[17], 'type_assurance_id', l);
        var ecoChecklist     = resolveChecklistSection(refs.typeEcoulements, sectionResults[18], 'type_ecoulement_id', l);
        var marchChecklist   = resolveChecklistSection(refs.typeMarches, sectionResults[19], 'type_marche_id', l);
        var orgChecklist     = resolveChecklistSection(refs.typeOrganisations, sectionResults[20], 'type_organisation_id', l);
        var etabChecklist    = resolveChecklistSection(refs.typeEtablissements, sectionResults[21], 'type_etablissement_id', l);

        var equipementsSections = {};
        if (batimentsItems.length)  equipementsSections[t('wizard_section_batiments', 'Bâtiments')]       = batimentsItems;
        if (materielsItems.length)  equipementsSections[t('wizard_section_materiels', 'Matériels')]       = materielsItems;
        if (mainOeuvreItems.length) equipementsSections[t('wizard_section_main_oeuvre', "Main d'œuvre")] = mainOeuvreItems;
        if (menageData)             equipementsSections[t('wizard_section_menage', 'Ménage agricole')]    = menageData;

        var eauSections = {};
        if (ouvragesItems.length)  eauSections[t('wizard_section_ouvrages', "Ouvrages d'eau")] = ouvragesItems;
        if (irrigationItems.length) eauSections[t('wizard_section_irrigation', 'Irrigation')]  = irrigationItems;
        if (intrantsChecklist && intrantsChecklist.items.length) {
            eauSections[t('wizard_section_intrants', 'Intrants')] = intrantsChecklist;
        }

        var elevageSections = {};
        if (cheptelItems.length)    elevageSections[t('wizard_cheptel', 'Cheptel')]       = cheptelItems;
        if (bovinsItems.length)     elevageSections[t('wizard_bovins', 'Bovins')]         = bovinsItems;
        if (avicultureItems.length) elevageSections[t('wizard_aviculture', 'Aviculture')] = avicultureItems;
        if (apicultureItems.length) elevageSections[t('wizard_apiculture', 'Apiculture')] = apicultureItems;

        var financementSections = {};
        if (finChecklist)     financementSections[t('wizard_financements', 'Financements')]    = finChecklist;
        if (creditChecklist)  financementSections[t('wizard_credits', 'Crédits bancaires')]   = creditChecklist;
        if (soutienChecklist) financementSections[t('wizard_soutiens', 'Soutiens publics')]   = soutienChecklist;

        var environnementSections = {};
        if (ecoChecklist)   environnementSections[t('wizard_ecoulements', 'Écoulements produits')]      = ecoChecklist;
        if (marchChecklist) environnementSections[t('wizard_marches', 'Marchés')]                       = marchChecklist;
        if (orgChecklist)   environnementSections[t('wizard_organisations', 'Organisations agricoles')] = orgChecklist;
        if (etabChecklist)  environnementSections[t('wizard_etablissements', 'Établissements proximité')] = etabChecklist;

        var culturesSections = {};
        if (culturesItems.length) culturesSections[t('wizard_cultures', 'Cultures')]                    = culturesItems;
        if (arbresItems.length)   culturesSections[t('wizard_arbres', 'Arbres fruitiers / forêts')]    = arbresItems;

        return {
            _raw: raw,          // keep reference so re-resolving is always possible
            meta: metaPairs,
            sections: {
                identification: metaPairs,
                superficies:    superficiesItems,
                cultures:       culturesSections,
                elevage:        elevageSections,
                equipements:    equipementsSections,
                eau:            eauSections,
                financement:    financementSections,
                assurances:     assurChecklist || [],
                environnement:  environnementSections
            }
        };
    }

    async function buildFromApi(recensementId, context) {
        if (!window.Api || typeof Api.getRecensement !== 'function') {
            throw new Error('Api unavailable');
        }
        var rid = Number(recensementId);
        if (!Number.isFinite(rid)) {
            throw new Error('Invalid recensement id');
        }

        var recensement = await Api.getRecensement(rid);

        // Load section data AND all reference tables in parallel
        var sectionResults = await Promise.all([
            safeRequest('/superficies/?recensement_id=' + rid, []),
            (window.Api && Api.getCultures
                ? Api.getCultures(rid).catch(function () { return []; })
                : safeRequest('/cultures/?recensement_id=' + rid, [])),
            (window.Api && Api.getArbres
                ? Api.getArbres(rid).catch(function () { return []; })
                : safeRequest('/arbres/?recensement_id=' + rid, [])),
            safeRequest('/cheptel/?recensement_id=' + rid, []),
            safeRequest('/cheptel/bovins/?recensement_id=' + rid, []),
            safeRequest('/cheptel/aviculture/?recensement_id=' + rid, []),
            safeRequest('/cheptel/apiculture/?recensement_id=' + rid, []),
            safeRequest('/batiments/?recensement_id=' + rid, []),
            safeRequest('/materiels/?recensement_id=' + rid, []),
            safeRequest('/main-oeuvre/?recensement_id=' + rid, []),
            safeRequest('/menage-agricole/?recensement_id=' + rid, null),
            safeRequest('/eau/ouvrages-eau/?recensement_id=' + rid, []),
            safeRequest('/eau/irrigation/?recensement_id=' + rid, []),
            safeRequest('/eau/intrants/?recensement_id=' + rid, null),
            safeRequest('/financements/?recensement_id=' + rid, []),
            safeRequest('/credit-bancaire/?recensement_id=' + rid, []),
            safeRequest('/soutien-public/?recensement_id=' + rid, []),
            safeRequest('/assurances-agricoles/?recensement_id=' + rid, []),
            safeRequest('/environnements/ecoulements-produits/?recensement_id=' + rid, []),
            safeRequest('/environnements/marches-produits/?recensement_id=' + rid, []),
            safeRequest('/environnements/organisations-agricoles/?recensement_id=' + rid, []),
            safeRequest('/environnements/etablissements-proximite/?recensement_id=' + rid, [])
        ]);

        var refs = await loadAllRefs(recensement.exploitation_id);

        // Store raw data so any future re-render can re-resolve with updated lang
        var raw = {
            _recensement:    recensement,
            _sectionResults: sectionResults,
            _refs:           refs,
            _context:        context || {}
        };

        return resolveReportData(raw);
    }

    function render(reportData, options) {
        ensureStyles();
        var opts = options || {};
        var data = reportData || { meta: [], sections: {} };
        var meta = data.meta || [];
        var sections = data.sections || {};
        var labels = sectionTitles();

        var actionsHtml = opts.showActions
            ? '<div class="rec-report-actions">'
                + (opts.showPrint !== false ? '<button type="button" class="app-btn app-btn-muted" data-report-action="print"><i class="fas fa-print"></i><span>' + esc(t('print', 'Imprimer')) + '</span></button>' : '')
                + (opts.showPdf !== false ? '<button type="button" class="app-btn app-btn-primary" data-report-action="pdf"><i class="fas fa-file-pdf"></i><span>' + esc(t('export_pdf', 'Exporter PDF')) + '</span></button>' : '')
            + '</div>'
            : '';

        // meta: if Array of {label, value} pairs use renderMetaGrid, else legacy object form
        var metaHtml = '';
        if (Array.isArray(meta) && meta.length && meta[0] && typeof meta[0].label !== 'undefined') {
            metaHtml = renderMetaGrid(meta);
        } else if (meta && typeof meta === 'object' && !Array.isArray(meta)) {
            // Legacy path: raw meta object — show as primitive grid (will show IDs in fallback)
            metaHtml = renderPrimitiveGrid(meta);
        }

        var orderedSectionKeys = [
            'identification', 'superficies', 'cultures', 'elevage',
            'equipements', 'eau', 'financement', 'assurances', 'environnement', 'validation'
        ];

        var dynamicKeys = Object.keys(sections).filter(function (key) {
            return orderedSectionKeys.indexOf(key) === -1;
        });
        var allKeys = orderedSectionKeys
            .concat(dynamicKeys)
            .filter(function (key) { return Object.prototype.hasOwnProperty.call(sections, key); });

        // identification section body: if it is the resolved meta pairs array, show as meta grid
        function renderIdentificationBody(secData) {
            if (Array.isArray(secData) && secData.length && secData[0] && typeof secData[0].label !== 'undefined') {
                return renderMetaGrid(secData);
            }
            return renderSectionBody(secData);
        }

        return ''
            + '<div class="rec-report rec-report-print-scope">'
            + '<div class="rec-report-header">'
            + '  <div>'
            + '    <h3 class="rec-report-title">' + esc(opts.title || t('dossier_detail', 'Dossier recensement')) + '</h3>'
            + (opts.subtitle ? '<p class="rec-report-subtitle">' + esc(opts.subtitle) + '</p>' : '')
            + '  </div>'
            + actionsHtml
            + '</div>'
            + (metaHtml ? '<div class="rec-report-section">' + metaHtml + '</div>' : '')
            + allKeys
                .filter(function (key) { return key !== 'identification'; })
                .map(function (sectionKey) {
                    var title = labels[sectionKey] || t('wizard_section_' + sectionKey, prettifyKey(sectionKey));
                    return ''
                        + '<section class="rec-report-section">'
                        + '  <h4 class="rec-report-section-title">' + esc(title) + '</h4>'
                        + renderSectionBody(sections[sectionKey])
                        + '</section>';
                }).join('')
            + '</div>';
    }

    function bindActions(container, reportData, options) {
        if (!container) return;
        container.querySelectorAll('[data-report-action="print"]').forEach(function (btn) {
            btn.addEventListener('click', function () {
                printReport(reportData, options);
            });
        });
        container.querySelectorAll('[data-report-action="pdf"]').forEach(function (btn) {
            btn.addEventListener('click', function () {
                exportPdf(reportData, options);
            });
        });
    }

    function mount(container, reportData, options) {
        if (!container) return;
        container.innerHTML = render(reportData, options);
        bindActions(container, reportData, options);

        // Auto-re-render when the user switches language — re-resolve FK names
        if (container._reportLangHandler) {
            window.removeEventListener('app:language-changed', container._reportLangHandler);
        }
        container._reportLangHandler = function () {
            // Re-resolve raw data with new language if available, else re-render as-is
            var live = (reportData && reportData._raw)
                ? resolveReportData(reportData._raw)
                : reportData;
            container.innerHTML = render(live, options);
            bindActions(container, live, options);
            // Update the handler reference to the freshly resolved data
            container._reportLangData = live;
        };
        window.addEventListener('app:language-changed', container._reportLangHandler);
    }

    function buildPrintStylesheet() {
        // Always-visible print stylesheet — no visibility tricks needed in dedicated popup
        var base = document.getElementById(STYLE_ID) ? document.getElementById(STYLE_ID).textContent : '';
        // Strip the @media print block from the base styles (it was designed for the SPA context)
        base = base.replace(/@media print\s*\{[^}]*(?:\{[^}]*\}[^}]*)*\}/g, '');
        return base
            + ' body { margin:0; padding:16px; font-family:system-ui,sans-serif; background:#fff; color:#1d2939; }'
            + ' .rec-report { display:flex; flex-direction:column; gap:14px; }'
            + ' .rec-report-actions { display:none !important; }'
            + ' .rec-report-section, .rec-report-header { break-inside:avoid-page; page-break-inside:avoid; }'
            + ' @page { size: A4; margin: 15mm; }';
    }

    function printDocumentHtml(reportData, options) {
        ensureStyles();
        // Re-resolve with current language so print always matches the active locale
        var live = (reportData && reportData._raw)
            ? resolveReportData(reportData._raw)
            : reportData;
        var lang = currentLang();
        var dir = lang === 'ar' ? 'rtl' : 'ltr';
        var title = (options && options.title) || t('dossier_detail', 'Dossier recensement');
        return ''
            + '<!doctype html><html lang="' + esc(lang) + '" dir="' + esc(dir) + '"><head>'
            + '<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            + '<title>' + esc(title) + '</title>'
            + '<style>' + buildPrintStylesheet() + '</style>'
            + '</head><body>'
            + render(live, Object.assign({}, options || {}, { showActions: false }))
            + '</body></html>';
    }

    function printReport(reportData, options) {
        var html = printDocumentHtml(reportData, options);
        var popup = window.open('', '_blank', 'noopener,noreferrer,width=1024,height=768');
        if (!popup) {
            if (window.UI && typeof window.UI.showToast === 'function') {
                window.UI.showToast(t('popup_blocked_print', "Popup bloquée, impossible d'imprimer."), 'warning');
            }
            return;
        }
        // Write synchronously then call print() — avoids blank-page race with onload
        popup.document.open();
        popup.document.write(html);
        popup.document.close();
        popup.focus();
        // Use parent window's setTimeout for reliability across popup origins
        setTimeout(function () { if (!popup.closed) { popup.focus(); popup.print(); } }, 500);
    }

    function exportPdf(reportData, options) {
        // Browser native route: opens print dialog with "Save as PDF" support.
        printReport(reportData, options || {});
    }

    window.RecensementReport = {
        render: render,
        mount: mount,
        print: printReport,
        exportPdf: exportPdf,
        normalizeWizardState: normalizeWizardState,
        sanitizeSectionData: sanitizeSectionData,
        buildFromApi: buildFromApi,
        resolveReportData: resolveReportData
    };
})();
