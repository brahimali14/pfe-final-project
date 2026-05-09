(function () {
    function t(key) {
        return (window.I18n && typeof window.I18n.t === "function") ? window.I18n.t(key) : key;
    }

    function render(state) {
        // Only render the report content — navigation buttons are in wizard-nav
        var html = "<div id='wizard-validation-report'></div>";
        return html;
    }

    function bind(state) {
        var target = document.getElementById('wizard-validation-report');
        if (!target) return;

        var rid = state && state.recordId;
        if (!rid || !window.RecensementReport || typeof window.RecensementReport.buildFromApi !== 'function') {
            // Fallback: wizard state not yet persisted — show loading skeleton
            target.innerHTML = '<div class="table-state-cell">'
                + '<i class="fas fa-info-circle"></i> '
                + t('wizard_save_first', 'Enregistrez d\'abord le dossier pour afficher le récapitulatif complet.')
                + '</div>';
            return;
        }

        target.innerHTML = '<div class="table-state-cell">'
            + '<i class="fas fa-spinner fa-spin app-spinner-inline"></i>'
            + '</div>';

        var ctx = {};
        if (state.dossier) {
            ctx.campaignName    = state.dossier.campagne_nom    || null;
            ctx.exploitationName = state.dossier.exploitation_nom || null;
        }

        window.RecensementReport.buildFromApi(rid, ctx).then(function (reportData) {
            var mountOpts = {
                title: t('wizard_summary_sections'),
                subtitle: '',  // Summary subtitle will be built from campaign + exploitation
                showActions: true,
                showPrint: true,
                showPdf: true
            };
            window.RecensementReport.mount(target, reportData, mountOpts);

            // Re-render on language toggle so labels + FK names update immediately
            if (target._validationLangHandler) {
                window.removeEventListener('app:language-changed', target._validationLangHandler);
            }
            target._validationLangHandler = function () {
                if (!document.body.contains(target)) {
                    window.removeEventListener('app:language-changed', target._validationLangHandler);
                    target._validationLangHandler = null;
                    return;
                }
                var fresh = (window.RecensementReport.resolveReportData && reportData._raw)
                    ? window.RecensementReport.resolveReportData(reportData._raw)
                    : reportData;
                window.RecensementReport.mount(target, fresh, mountOpts);
            };
            window.addEventListener('app:language-changed', target._validationLangHandler);
        }).catch(function (err) {
            target.innerHTML = '<div class="table-state-cell error-state">'
                + '<i class="fas fa-exclamation-triangle"></i> '
                + (err && err.message ? err.message : t('generic_error', 'Erreur de chargement'))
                + '</div>';
        });
    }

    function collect(state) {
        state.dossier.sections.validation = {
            validated_at: new Date().toISOString()
        };
    }

    async function persist() {
        // No dedicated API resource for validation summary.
    }

    async function loadExisting(state) {
        if (!state.dossier.sections.validation) {
            state.dossier.sections.validation = {};
        }
    }

    function evaluate(state) {
        if (!state.dossier.exploitation_id || !state.dossier.campagne_id) {
            return "empty";
        }
        return "partial";
    }

    window.WizardSections = window.WizardSections || {};
    window.WizardSections.validation = {
        render: render,
        bind: bind,
        collect: collect,
        persist: persist,
        loadExisting: loadExisting,
        evaluate: evaluate
    };
})();