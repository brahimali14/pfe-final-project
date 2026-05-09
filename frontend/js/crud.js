(function () {
    function escapeHtml(value) {
        if (window.CrudTable && typeof window.CrudTable.escapeHtml === 'function') {
            return window.CrudTable.escapeHtml(value);
        }
        return String(value == null ? '' : value)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    function _appendQuery(path, params) {
        var hasQuery = path.indexOf('?') >= 0;
        var queryParams = new URLSearchParams(params || {});
        Array.from(queryParams.keys()).forEach(function (key) {
            var value = queryParams.get(key);
            if (value === '' || value == null) queryParams.delete(key);
        });
        var qs = queryParams.toString();
        if (!qs) return path;
        return path + (hasQuery ? '&' : '?') + qs;
    }

    function _stripPagingParams(path) {
        var parts = String(path || '').split('?');
        var base = parts[0] || '';
        var params = new URLSearchParams(parts[1] || '');
        params.delete('skip');
        params.delete('limit');
        var qs = params.toString();
        return qs ? (base + '?' + qs) : base;
    }

    function _extractRows(data) {
        return Array.isArray(data) ? data : (Array.isArray(data && data.items) ? data.items : []);
    }

    function _extractTotal(data, rows, fallback) {
        if (data && typeof data.total === 'number') return data.total;
        if (data && typeof data.count === 'number') return data.count;
        if (data && typeof data.total_count === 'number') return data.total_count;
        if (typeof fallback === 'number') return fallback;
        return Array.isArray(rows) ? rows.length : 0;
    }

    async function loadPage(endpoint, options) {
        var opt = options || {};
        var page = Math.max(1, Number(opt.page) || 1);
        var limit = Math.max(1, Number(opt.limit) || 50);
        var skip = (page - 1) * limit;
        var path = _appendQuery(endpoint, { skip: skip, limit: limit });
        var data = await Api.request(path, {
            method: opt.method || 'GET',
            auth: opt.auth !== false,
            silent: !!opt.silent
        });
        var rows = _extractRows(data);
        var total = _extractTotal(data, rows, opt.totalFallback);

        if (!(data && typeof data.total === 'number') && opt.resolveTotal !== false) {
            total = await fetchCount(_stripPagingParams(endpoint), {
                auth: opt.auth !== false,
                silent: true,
                limit: opt.countLimit || 500,
                guardMax: opt.countGuardMax || 200
            });
        }

        return {
            rows: rows,
            total: total,
            page: page,
            limit: limit,
            skip: skip,
            totalPages: Math.max(1, Math.ceil((total || 0) / limit))
        };
    }

    function renderPagination(container, config) {
        var cfg = config || {};
        if (!container) return;

        var page = Math.max(1, Number(cfg.page) || 1);
        var limit = Math.max(1, Number(cfg.limit) || 1);
        var total = Math.max(0, Number(cfg.total) || 0);
        var totalPages = Math.max(1, Math.ceil(total / limit) || 1);
        var disabled = !!cfg.disabled;
        var lang = (window.I18n && typeof window.I18n.getLanguage === 'function') ? window.I18n.getLanguage() : 'fr';

        if (total <= limit && totalPages <= 1) {
            container.innerHTML = '';
            return;
        }

        container.innerHTML = '';

        var summary = document.createElement('div');
        summary.className = 'pagination-summary';
        summary.textContent = lang === 'ar'
            ? ('الصفحة ' + page + ' من ' + totalPages + ' • ' + total + ' عنصر')
            : ('Page ' + page + ' / ' + totalPages + ' • ' + total + ' elements');

        var prevBtn = document.createElement('button');
        prevBtn.type = 'button';
        prevBtn.className = 'app-btn app-btn-muted pagination-btn';
        prevBtn.textContent = window.t ? window.t('pagination_previous') : 'Precedent';
        prevBtn.disabled = disabled || page <= 1;

        var nextBtn = document.createElement('button');
        nextBtn.type = 'button';
        nextBtn.className = 'app-btn app-btn-muted pagination-btn';
        nextBtn.textContent = window.t ? window.t('pagination_next') : 'Suivant';
        nextBtn.disabled = disabled || page >= totalPages;

        if (typeof cfg.onChange === 'function') {
            prevBtn.addEventListener('click', function () {
                if (page > 1) cfg.onChange(page - 1);
            });
            nextBtn.addEventListener('click', function () {
                if (page < totalPages) cfg.onChange(page + 1);
            });
        }

        container.appendChild(summary);
        container.appendChild(prevBtn);
        container.appendChild(nextBtn);
    }

    async function loadTable(endpoint, tableBody, renderFunction, options) {
        var opt = options || {};
        var loadingHtml = opt.loadingHtml || '<tr><td class="table-state-cell"><i class="fas fa-spinner fa-spin app-spinner-inline"></i></td></tr>';
        var emptyMessage = opt.emptyMessage || 'Aucune donnee';
        var emptyColspan = opt.emptyColspan || 1;

        if (tableBody) tableBody.innerHTML = loadingHtml;

        try {
            var data = await Api.request(endpoint, {
                method: opt.method || 'GET',
                auth: opt.auth !== false,
                silent: !!opt.silent
            });
            var rows = Array.isArray(data) ? data : (Array.isArray(data && data.items) ? data.items : []);
            if (!rows.length && tableBody && !renderFunction) {
                tableBody.innerHTML = '<tr><td colspan="' + emptyColspan + '" class="table-state-cell">' + emptyMessage + '</td></tr>';
            }
            if (renderFunction) renderFunction(rows, tableBody);
            return rows;
        } catch (err) {
            if (tableBody) {
                tableBody.innerHTML = '<tr><td colspan="' + emptyColspan + '" class="table-state-cell error-state">'
                    + '<i class="fas fa-exclamation-triangle"></i> '
                    + escapeHtml((err && err.message) || 'Erreur serveur')
                    + '</td></tr>';
            }
            throw err;
        }
    }

    async function submitForm(endpoint, formData, method, options) {
        var opt = options || {};
        var verb = method || 'POST';
        var path = endpoint;
        if (opt.id !== undefined && opt.id !== null && opt.id !== '') {
            path = endpoint.replace(/\/$/, '') + '/' + encodeURIComponent(String(opt.id));
        }
        return Api.request(path, {
            method: verb,
            body: formData,
            auth: opt.auth !== false,
            silent: !!opt.silent
        });
    }

    async function deleteItem(endpoint, id, options) {
        var opt = options || {};
        var path = endpoint.replace(/\/$/, '') + '/' + encodeURIComponent(String(id));
        return Api.request(path, {
            method: 'DELETE',
            auth: opt.auth !== false,
            silent: !!opt.silent
        });
    }

    async function fetchAllPages(endpoint, options) {
        var opt = options || {};
        var limit = opt.limit || 500;
        var guardMax = opt.guardMax || 200;
        var all = [];
        var skip = 0;
        var guard = 0;

        while (guard < guardMax) {
            guard += 1;
            var path = _appendQuery(endpoint, { skip: skip, limit: limit });
            var chunk = await Api.request(path, {
                method: 'GET',
                auth: opt.auth !== false,
                silent: !!opt.silent
            });
            var rows = Array.isArray(chunk) ? chunk : (Array.isArray(chunk && chunk.items) ? chunk.items : []);
            all = all.concat(rows);
            if (rows.length < limit) break;
            skip += limit;
        }
        return all;
    }

    async function fetchCount(endpoint, options) {
        var rows = await fetchAllPages(endpoint, options);
        return rows.length;
    }

    window.Crud = {
        loadTable: loadTable,
        loadPage: loadPage,
        renderPagination: renderPagination,
        submitForm: submitForm,
        deleteItem: deleteItem,
        fetchAllPages: fetchAllPages,
        fetchCount: fetchCount
    };
})();