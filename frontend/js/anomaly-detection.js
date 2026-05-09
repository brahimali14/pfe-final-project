(function () {
    var state = {
        skip: 0,
        limit: 50,
        loading: false,
    };

    function q(id) {
        return document.getElementById(id);
    }

    function fmt(value) {
        if (value == null || value === '') return '-';
        return String(value);
    }

    function setLoading(isLoading) {
        state.loading = isLoading;
        var tbody = q('anomaly-tbody');
        if (!tbody) return;
        if (isLoading) {
            tbody.innerHTML = '<tr><td colspan="7" class="table-state-cell"><i class="fas fa-spinner fa-spin app-spinner-inline"></i></td></tr>';
        }
    }

    function renderRows(rows) {
        var tbody = q('anomaly-tbody');
        if (!tbody) return;
        if (!rows || !rows.length) {
            tbody.innerHTML = '<tr><td colspan="7" class="table-state-cell">' + (window.t ? window.t('no_data') : 'No data') + '</td></tr>';
            return;
        }

        tbody.innerHTML = rows.map(function (row) {
            var reviewed = row.supervisor_reviewed
                ? '<span class="status-badge status-completed">' + (window.t ? window.t('yes') : 'Yes') + '</span>'
                : '<span class="status-badge status-in-progress">' + (window.t ? window.t('no') : 'No') + '</span>';

            var actionCell = row.supervisor_reviewed
                ? '<span>-</span>'
                : '<button class="app-btn app-btn-xs app-btn-primary" data-review-id="' + row.id + '">' + (window.t ? window.t('mark_reviewed') : 'Mark reviewed') + '</button>';

            return [
                '<tr>',
                '<td>' + fmt(row.created_at) + '</td>',
                '<td>' + fmt(row.exploitation_id) + '</td>',
                '<td>' + fmt(row.anomaly_type) + '</td>',
                '<td>' + fmt(row.severity) + '</td>',
                '<td>' + fmt(row.message) + '</td>',
                '<td>' + reviewed + '</td>',
                '<td>' + actionCell + '</td>',
                '</tr>'
            ].join('');
        }).join('');

        tbody.querySelectorAll('[data-review-id]').forEach(function (btn) {
            btn.addEventListener('click', function () {
                var id = Number(btn.getAttribute('data-review-id'));
                if (!id) return;
                reviewAnomaly(id);
            });
        });
    }

    function collectFilters() {
        return {
            exploitation_id: q('anomaly-filter-exploitation') && q('anomaly-filter-exploitation').value ? Number(q('anomaly-filter-exploitation').value) : null,
            anomaly_type: q('anomaly-filter-type') ? q('anomaly-filter-type').value.trim() : null,
            severity: q('anomaly-filter-severity') ? q('anomaly-filter-severity').value : null,
            supervisor_reviewed: q('anomaly-filter-reviewed') && q('anomaly-filter-reviewed').value !== ''
                ? q('anomaly-filter-reviewed').value === 'true'
                : null,
            skip: state.skip,
            limit: state.limit,
        };
    }

    async function loadAnomalies() {
        if (!window.Api || typeof window.Api.getAnomalies !== 'function') return;
        setLoading(true);
        try {
            var rows = await window.Api.getAnomalies(collectFilters());
            renderRows(rows || []);
        } catch (err) {
            console.error('load anomalies failed', err);
            if (window.UI && typeof window.UI.showError === 'function') {
                window.UI.showError(window.t ? window.t('anomalies_load_error') : 'Error loading anomalies');
            }
            renderRows([]);
        } finally {
            setLoading(false);
        }
    }

    async function reviewAnomaly(anomalyId) {
        if (!window.Api || typeof window.Api.reviewAnomaly !== 'function') return;
        try {
            await window.Api.reviewAnomaly(anomalyId, true);
            if (window.UI && typeof window.UI.showSuccess === 'function') {
                window.UI.showSuccess(window.t ? window.t('anomaly_reviewed') : 'Anomaly marked as reviewed');
            }
            await loadAnomalies();
        } catch (err) {
            console.error('review anomaly failed', err);
            if (window.UI && typeof window.UI.showError === 'function') {
                window.UI.showError(window.t ? window.t('anomaly_review_error') : 'Error while updating anomaly');
            }
        }
    }

    window.AnomalyPage = {
        load: loadAnomalies,
        applyFilters: function () {
            state.skip = 0;
            loadAnomalies();
        },
        resetFilters: function () {
            if (q('anomaly-filter-exploitation')) q('anomaly-filter-exploitation').value = '';
            if (q('anomaly-filter-type')) q('anomaly-filter-type').value = '';
            if (q('anomaly-filter-severity')) q('anomaly-filter-severity').value = '';
            if (q('anomaly-filter-reviewed')) q('anomaly-filter-reviewed').value = '';
            state.skip = 0;
            loadAnomalies();
        },
    };

    window.PageMount = function () {
        loadAnomalies();
    };

    window.PageUnmount = function () {};
})();
