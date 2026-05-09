(function () {
    var state = {
        page: 1,
        limit: 50,
        total: 0,
        rows: [],
        alive: false,
        onLanguageChanged: null,
    };

    function q(id) {
        return document.getElementById(id);
    }

    function esc(value) {
        return String(value == null ? '' : value)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/\"/g, '&quot;');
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

    function collectFilters() {
        var userIdRaw = (q('login-filter-user') || {}).value;
        var userId = userIdRaw ? Number(userIdRaw) : null;
        if (!Number.isFinite(userId)) userId = null;

        var dateFromRaw = (q('login-filter-date-from') || {}).value;
        var dateToRaw = (q('login-filter-date-to') || {}).value;

        return {
            user_id: userId,
            email: (q('login-filter-email') || {}).value ? String((q('login-filter-email') || {}).value).trim() : null,
            role_name: (q('login-filter-role') || {}).value ? String((q('login-filter-role') || {}).value).trim() : null,
            login_status: (q('login-filter-status') || {}).value ? String((q('login-filter-status') || {}).value).trim() : null,
            ip_address: (q('login-filter-ip') || {}).value ? String((q('login-filter-ip') || {}).value).trim() : null,
            start_date: dateFromRaw ? new Date(dateFromRaw).toISOString() : null,
            end_date: dateToRaw ? new Date(dateToRaw).toISOString() : null,
            offset: (state.page - 1) * state.limit,
            limit: state.limit,
        };
    }

    function renderRows() {
        var tbody = q('login-monitoring-tbody');
        if (!tbody) return;

        if (!state.rows.length) {
            tbody.innerHTML = '<tr><td colspan="7" class="table-state-cell">' + (window.t ? window.t('no_data') : 'No data') + '</td></tr>';
            return;
        }

        tbody.innerHTML = state.rows.map(function (row) {
            return '<tr>'
                + '<td>' + esc(formatDateTime(row.created_at)) + '</td>'
                + '<td>' + esc(row.email || '—') + '</td>'
                + '<td>' + esc(row.user_id != null ? ('#' + row.user_id) : '—') + '</td>'
                + '<td>' + esc(row.role_name || '—') + '</td>'
                + '<td>' + esc(row.login_status || '—') + '</td>'
                + '<td>' + esc(row.ip_address || '—') + '</td>'
                + '<td>' + esc(row.attempt_reason || '—') + '</td>'
                + '</tr>';
        }).join('');
    }

    function renderSuspicious(data) {
        var container = q('login-suspicious-container');
        if (!container) return;

        var suspiciousIps = Array.isArray(data && data.suspicious_ips) ? data.suspicious_ips : [];
        var suspiciousEmails = Array.isArray(data && data.suspicious_emails) ? data.suspicious_emails : [];

        if (!suspiciousIps.length && !suspiciousEmails.length) {
            container.innerHTML = '<span>' + (window.t ? window.t('no_suspicious_activity') : 'No suspicious activity') + '</span>';
            return;
        }

        var ipItems = suspiciousIps.map(function (item) {
            return '<li><strong>' + esc(item.ip || '—') + '</strong> — ' + esc(item.failed_count) + '</li>';
        }).join('');

        var emailItems = suspiciousEmails.map(function (item) {
            return '<li><strong>' + esc(item.email || '—') + '</strong> — ' + esc(item.failed_count) + '</li>';
        }).join('');

        container.innerHTML = [
            '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:10px;">',
            '<div>',
            '<h4 style="margin:0 0 6px;" data-i18n="suspicious_ips">IPs suspectes</h4>',
            ipItems ? '<ul style="margin:0;padding-left:18px;">' + ipItems + '</ul>' : '<span>' + (window.t ? window.t('none') : 'None') + '</span>',
            '</div>',
            '<div>',
            '<h4 style="margin:0 0 6px;" data-i18n="suspicious_emails">Emails suspects</h4>',
            emailItems ? '<ul style="margin:0;padding-left:18px;">' + emailItems + '</ul>' : '<span>' + (window.t ? window.t('none') : 'None') + '</span>',
            '</div>',
            '</div>'
        ].join('');

        if (window.I18n && typeof window.I18n.applyTranslations === 'function') {
            window.I18n.applyTranslations(container);
        }
    }

    function renderPagination() {
        var container = q('login-monitoring-pagination');
        if (!container || !window.Crud || typeof window.Crud.renderPagination !== 'function') return;
        window.Crud.renderPagination(container, {
            page: state.page,
            limit: state.limit,
            total: state.total,
            onChange: function (nextPage) {
                state.page = nextPage;
                loadAttempts();
            },
        });
    }

    async function loadAttempts() {
        if (!state.alive || !window.Api || typeof window.Api.getLoginAttempts !== 'function') return;

        var tbody = q('login-monitoring-tbody');
        if (tbody) {
            tbody.innerHTML = '<tr><td colspan="7" class="table-state-cell"><i class="fas fa-spinner fa-spin app-spinner-inline"></i></td></tr>';
        }

        try {
            var result = await window.Api.getLoginAttempts(collectFilters());
            if (!state.alive) return;
            state.rows = Array.isArray(result && result.data) ? result.data : [];
            state.total = Number(result && result.total) || 0;
            renderRows();
            renderPagination();
        } catch (error) {
            if (!state.alive) return;
            if (tbody) {
                tbody.innerHTML = '<tr><td colspan="7" class="table-state-cell error-state">' + esc(error.message || (window.t ? window.t('generic_error') : 'Erreur')) + '</td></tr>';
            }
        }
    }

    async function loadSuspiciousActivity() {
        if (!state.alive || !window.Api || typeof window.Api.getSuspiciousLoginActivity !== 'function') return;

        var container = q('login-suspicious-container');
        if (container) {
            container.innerHTML = '<i class="fas fa-spinner fa-spin app-spinner-inline"></i>';
        }

        try {
            var payload = await window.Api.getSuspiciousLoginActivity({
                max_failed_attempts: 5,
                time_window_minutes: 15,
            });
            if (!state.alive) return;
            renderSuspicious(payload || {});
        } catch (error) {
            if (!state.alive) return;
            if (container) {
                container.innerHTML = '<span class="error-state">' + esc(error.message || (window.t ? window.t('generic_error') : 'Erreur')) + '</span>';
            }
        }
    }

    function resetFilters() {
        ['login-filter-email', 'login-filter-user', 'login-filter-status', 'login-filter-role', 'login-filter-ip', 'login-filter-date-from', 'login-filter-date-to']
            .forEach(function (id) {
                var element = q(id);
                if (element) element.value = '';
            });
        state.page = 1;
        loadAttempts();
        loadSuspiciousActivity();
    }

    function applyFilters() {
        state.page = 1;
        loadAttempts();
        loadSuspiciousActivity();
    }

    window.LoginMonitoringPage = {
        applyFilters: applyFilters,
        resetFilters: resetFilters,
        refreshSuspicious: loadSuspiciousActivity,
    };

    window.PageMount = function () {
        state.alive = true;
        state.onLanguageChanged = function () {
            renderRows();
            if (window.I18n && typeof window.I18n.applyTranslations === 'function') {
                window.I18n.applyTranslations(document.querySelector('.content'));
            }
            loadSuspiciousActivity();
        };
        window.addEventListener('app:language-changed', state.onLanguageChanged);

        if (window.renderPageNavButtons && typeof window.renderPageNavButtons === 'function') {
            window.renderPageNavButtons('page-nav-actions', loadAttempts);
        }

        loadAttempts();
        loadSuspiciousActivity();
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
