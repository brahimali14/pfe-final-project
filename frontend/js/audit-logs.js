(function () {
    var state = {
        page: 1,
        limit: 50,
        total: 0,
        rows: [],
        alive: false,
        onLanguageChanged: null,
    };

    function esc(value) {
        return String(value == null ? '' : value)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    function formatDateTime(value) {
        if (!value) return '—';
        if (window.I18nFormatters && typeof window.I18nFormatters.formatDateTime === 'function') {
            return window.I18nFormatters.formatDateTime(value, { empty: '—' });
        }
        var date = new Date(value);
        if (Number.isNaN(date.getTime())) return String(value);
        var locale = (window.I18n && typeof window.I18n.getLanguage === 'function' && window.I18n.getLanguage() === 'ar')
            ? 'ar-DZ'
            : 'fr-FR';
        return date.toLocaleString(locale);
    }

    function buildFilters() {
        var userIdRaw = (document.getElementById('audit-filter-user') || {}).value;
        var entityType = (document.getElementById('audit-filter-entity') || {}).value;
        var action = (document.getElementById('audit-filter-action') || {}).value;
        var dateFromRaw = (document.getElementById('audit-filter-date-from') || {}).value;
        var dateToRaw = (document.getElementById('audit-filter-date-to') || {}).value;

        var userId = userIdRaw ? Number(userIdRaw) : null;
        if (!Number.isFinite(userId)) userId = null;

        return {
            user_id: userId,
            entity_type: entityType ? String(entityType).trim() : null,
            action: action ? String(action).trim() : null,
            date_from: dateFromRaw ? new Date(dateFromRaw).toISOString() : null,
            date_to: dateToRaw ? new Date(dateToRaw).toISOString() : null,
        };
    }

    function renderRows() {
        var tbody = document.getElementById('audit-logs-tbody');
        if (!tbody) return;

        if (!state.rows.length) {
            tbody.innerHTML = '<tr><td colspan="6" class="table-state-cell">' + (window.t ? window.t('no_audit_logs') : 'Aucun journal') + '</td></tr>';
            return;
        }

        tbody.innerHTML = state.rows.map(function (row) {
            var userDisplay = row.user_display_name || row.user_email || (row.user_id != null ? ('#' + row.user_id) : '—');
            var changes = '';
            if (row.before_data || row.after_data) {
                changes = '<details><summary>' + (window.t ? window.t('view_detail') : 'Voir detail') + '</summary>'
                    + '<pre style="white-space:pre-wrap;max-width:420px;">'
                    + esc(JSON.stringify({ before: row.before_data, after: row.after_data }, null, 2))
                    + '</pre></details>';
            } else {
                changes = '—';
            }

            return '<tr>'
                + '<td>' + esc(formatDateTime(row.timestamp)) + '</td>'
                + '<td>' + esc(userDisplay) + '</td>'
                + '<td>' + esc(row.action || '—') + '</td>'
                + '<td>' + esc(row.entity_type || '—') + '</td>'
                + '<td>' + esc(row.entity_id) + '</td>'
                + '<td>' + changes + '</td>'
                + '</tr>';
        }).join('');
    }

    function renderPagination() {
        var container = document.getElementById('audit-logs-pagination');
        if (!container || !window.Crud || typeof window.Crud.renderPagination !== 'function') return;
        window.Crud.renderPagination(container, {
            page: state.page,
            limit: state.limit,
            total: state.total,
            onChange: function (nextPage) {
                state.page = nextPage;
                loadLogs();
            }
        });
    }

    async function loadLogs() {
        if (!state.alive) return;

        var tbody = document.getElementById('audit-logs-tbody');
        if (tbody) {
            tbody.innerHTML = '<tr><td colspan="6" class="table-state-cell"><i class="fas fa-spinner fa-spin app-spinner-inline"></i></td></tr>';
        }

        try {
            var filters = buildFilters();
            var payload = Object.assign({}, filters, {
                skip: (state.page - 1) * state.limit,
                limit: state.limit,
            });

            var rows = await Api.getAuditLogs(payload);
            if (!state.alive) return;
            state.rows = Array.isArray(rows) ? rows : [];
            state.total = ((state.page - 1) * state.limit) + state.rows.length + (state.rows.length === state.limit ? state.limit : 0);
            renderRows();
            renderPagination();
        } catch (error) {
            if (!state.alive) return;
            if (tbody) {
                tbody.innerHTML = '<tr><td colspan="6" class="table-state-cell error-state">' + esc(error.message || (window.t ? window.t('generic_error') : 'Erreur')) + '</td></tr>';
            }
        }
    }

    function resetFilters() {
        var ids = ['audit-filter-user', 'audit-filter-entity', 'audit-filter-action', 'audit-filter-date-from', 'audit-filter-date-to'];
        ids.forEach(function (id) {
            var element = document.getElementById(id);
            if (element) element.value = '';
        });
        state.page = 1;
        loadLogs();
    }

    function applyFilters() {
        state.page = 1;
        loadLogs();
    }

    window.AuditLogsPage = {
        applyFilters: applyFilters,
        resetFilters: resetFilters,
    };

    window.PageMount = function () {
        state.alive = true;
        state.onLanguageChanged = function () {
            renderRows();
            if (window.I18n && typeof window.I18n.applyTranslations === 'function') {
                window.I18n.applyTranslations(document.querySelector('.content'));
            }
        };
        window.addEventListener('app:language-changed', state.onLanguageChanged);

        if (window.renderPageNavButtons && typeof window.renderPageNavButtons === 'function') {
            window.renderPageNavButtons('page-nav-actions', loadLogs);
        }

        loadLogs();
    };

    window.PageUnmount = function () {
        state.alive = false;
        state.rows = [];
        if (state.onLanguageChanged) {
            window.removeEventListener('app:language-changed', state.onLanguageChanged);
            state.onLanguageChanged = null;
        }
    };
})();