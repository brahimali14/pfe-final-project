(function () {
    function escapeHtml(value) {
        return String(value == null ? '' : value)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    function renderTable(cfg) {
        var tbody = cfg.tbody;
        var rows = cfg.rows || [];
        var columns = cfg.columns || [];
        var actions = cfg.actions || [];
        var emptyMessage = cfg.emptyMessage || 'Aucune donnee';
        var emptyColspan = columns.length + (actions.length ? 1 : 0);
        var rowIdField = cfg.rowIdField || 'id';

        if (!tbody) return;

        if (!rows.length) {
            tbody.innerHTML = '<tr><td colspan="' + emptyColspan + '" class="table-state-cell">' + emptyMessage + '</td></tr>';
            return;
        }

        tbody.innerHTML = rows.map(function (row, i) {
            var cells = columns.map(function (col) {
                var raw = typeof col.format === 'function' ? col.format(row, i) : row[col.key];
                var cls = col.className ? (' class="' + col.className + '"') : '';
                return '<td' + cls + '>' + escapeHtml(raw == null ? '—' : raw) + '</td>';
            }).join('');

            var actionsHtml = '';
            if (actions.length) {
                var rowId = row[rowIdField];
                actionsHtml = '<td class="text-center">' + actions.map(function (a) {
                    return '<button onclick="' + a.handler + '(\'' + escapeHtml(rowId) + '\')" class="' + (a.className || 'icon-btn') + '" title="' + escapeHtml(a.title || '') + '">'
                        + '<i class="' + (a.icon || 'fas fa-circle') + '"></i></button>';
                }).join(' ') + '</td>';
            }
            return '<tr>' + cells + actionsHtml + '</tr>';
        }).join('');
    }

    window.CrudTable = {
        renderTable: renderTable,
        escapeHtml: escapeHtml
    };
})();