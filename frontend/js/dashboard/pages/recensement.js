/**
 * Recensement Page Module
 * Handles data fetching and rendering for the Recensement section
 */
const RecensementPage = (() => {
    // Local filters for this module
    const localFilters = { status: null };

    /**
     * Helper to safely update KPI element text content and dynamic labels
     */
    const updateKpi = (elementId, item, lang) => {
        const valueElement = document.getElementById(elementId);
        if (valueElement) {
            const value = lang === 'ar' ? item.value_ar : item.value_fr;
            valueElement.textContent = value !== null && value !== undefined ? value : '';
            
            const card = valueElement.closest('.stat-card');
            if (card) {
                card.style.borderLeft = 'none';

                // BUG-06: Sync labels from API response
                const labelEl = card.querySelector('.stat-label');
                if (labelEl && item.label_fr) {
                    labelEl.setAttribute('data-fr', item.label_fr);
                    labelEl.setAttribute('data-ar', item.label_ar || item.label_fr);
                    labelEl.textContent = lang === 'ar' ? (item.label_ar || item.label_fr) : item.label_fr;
                }
            }
        }
    };

    /**
     * Renders the recensement page by fetching data and updating the DOM
     */
    const render = async () => {
        try {
            const globalFilters = FilterState.getState();
            const filters = { ...globalFilters, ...localFilters };
            const lang = filters.lang || 'fr';

            // Fetch data — endpoints corrected to match backend router
            const [kpis, pipeline, statuts] = await Promise.all([
                ApiService.fetchData('/recensement/kpis', filters),
                ApiService.fetchData('/recensement/pipeline', filters),
                ApiService.fetchData('/recensement/statuts', filters)
            ]);

            // Update KPIs — keys corrected to match backend KpiItem.key values
            if (kpis && kpis.items) {
                const kpiMap = {
                    'total_recensements':  'kpi-recensement-1',
                    'pct_valides':         'kpi-recensement-2',
                    'pct_en_attente_ctrl': 'kpi-recensement-3',
                    'pct_rejetes':         'kpi-recensement-4',
                };
                kpis.items.forEach(it => {
                    const elementId = kpiMap[it.key];
                    if (elementId) {
                        updateKpi(elementId, it, lang);
                    }
                });
            }

            // Render Chart: Pipeline statuts (Bar — stacked)
            ChartFactory.create('chart-recensement-pipeline', {
                type: 'bar',
                data: {
                    labels: lang === 'ar' ? (pipeline?.labels_ar || pipeline?.labels || []) : (pipeline?.labels || []),
                    datasets: [{ 
                        label: lang === 'ar' ? 'نسبة كل حالة' : '% par statut', 
                        data: pipeline?.data || [], 
                        backgroundColor: ['#1C4B2D', '#D4AF37', '#2980b9', '#e74c3c', '#7f8c8d']
                    }]
                },
                options: { 
                    responsive: true, 
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false },
                        title: { display: false }
                    }
                }
            });

            // Render Chart: Statuts (Pie)
            ChartFactory.create('chart-recensement-statuts', {
                type: 'pie',
                data: {
                    labels: lang === 'ar' ? (statuts?.labels_ar || statuts?.labels || []) : (statuts?.labels || []),
                    datasets: [{ 
                        data: statuts?.data || [], 
                        backgroundColor: ['#1C4B2D', '#D4AF37', '#2980b9', '#e74c3c', '#7f8c8d'] 
                    }]
                },
                options: { 
                    responsive: true, 
                    maintainAspectRatio: false, 
                    plugins: { 
                        legend: { display: true, position: 'bottom' },
                        title: { display: false }
                    } 
                }
            });
        } catch (e) { 
            console.error('Error rendering recensement page:', e); 
        }
    };

    /**
     * Interface methods for extra filters
     */
    const getExtraFiltersHTML = (lang) => {
        return `
        <div style="display:flex;flex-direction:column;gap:6px;min-width:160px;">
            <label style="font-size:11px;font-weight:700;color:var(--primary);text-transform:uppercase;letter-spacing:0.5px;">
                ${lang === 'ar' ? 'الحالة' : 'Statut'}
            </label>
            <select id="filter-status" class="g9-filter-select"
                style="border:1px solid rgba(28,75,45,0.2);border-radius:15px;padding:10px 12px;font-size:13px;background:rgba(255,255,255,0.8);color:var(--primary-dark);cursor:pointer;font-family:inherit;transition:all 0.3s;"
                onmouseenter="this.style.borderColor='rgba(28,75,45,0.5)';this.style.boxShadow='0 0 0 3px rgba(28,75,45,0.08)'"
                onmouseleave="this.style.borderColor='rgba(28,75,45,0.2)';this.style.boxShadow='none'">
                <option value="">${lang === 'ar' ? 'الكل' : 'Tous'}</option>
                <option value="V" ${localFilters.status === 'V' ? 'selected' : ''}>${lang === 'ar' ? 'مقبول' : 'Validé'}</option>
                <option value="R" ${localFilters.status === 'R' ? 'selected' : ''}>${lang === 'ar' ? 'مرفوض' : 'Rejeté'}</option>
            </select>
        </div>`;
    };

    const bindExtraFilterEvents = () => {
        const el = document.getElementById('filter-status');
        if (el) el.addEventListener('change', e => { 
            localFilters.status = e.target.value || null; 
            render(); 
        });
    };

    // ── HTML Template ──────────────────────────────────────────
    const _buildHTML = (lang) => `
        <!-- Section group card (KPIs) -->
        <div class="stat-card g9-section-group" style="padding:20px 24px;margin-bottom:24px;">
            <div style="border-bottom:2px solid rgba(212,175,55,0.3);padding-bottom:12px;margin-bottom:16px;">
                <h3 style="color:var(--primary-dark);font-size:14px;font-weight:700;text-transform:uppercase;letter-spacing:0.5px;"
                    data-fr="INDICATEURS" data-ar="المؤشرات">${lang === 'ar' ? 'المؤشرات' : 'INDICATEURS'}</h3>
            </div>
            <div class="g9-stats-grid">
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-recensement-1">—</div><div class="g9-kpi-icon"><i class="fas fa-clipboard-list"></i></div></div>
                    <div class="g9-kpi-label" data-fr="Total Recensements" data-ar="إجمالي الإحصاءات">${lang === 'ar' ? 'إجمالي الإحصاءات' : 'Total Recensements'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-recensement-2">—</div><div class="g9-kpi-icon"><i class="fas fa-shield-halved"></i></div></div>
                    <div class="g9-kpi-label" data-fr="% Validées" data-ar="% مصادق عليها">${lang === 'ar' ? '% مصادق عليها' : '% Validées'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-recensement-3">—</div><div class="g9-kpi-icon"><i class="fas fa-flag"></i></div></div>
                    <div class="g9-kpi-label" data-fr="% En attente contrôle" data-ar="% قيد المراقبة">${lang === 'ar' ? '% قيد المراقبة' : '% En attente contrôle'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-recensement-4">—</div><div class="g9-kpi-icon"><i class="fas fa-triangle-exclamation"></i></div></div>
                    <div class="g9-kpi-label" data-fr="% Rejetées" data-ar="% مرفوضة">${lang === 'ar' ? '% مرفوضة' : '% Rejetées'}</div>
                </div>
            </div>
        </div>

        <!-- Section wrapper card (Charts) -->
        <div class="stat-card" style="padding:24px;margin-top:20px;box-shadow:0 4px 20px rgba(28,75,45,0.07);">
            <div style="border-bottom:2px solid rgba(212,175,55,0.3);padding-bottom:12px;margin-bottom:20px;">
                <h3 style="color:var(--primary-dark);font-size:14px;font-weight:700;text-transform:uppercase;letter-spacing:0.5px;"
                    data-fr="ANALYSES GRAPHIQUES" data-ar="التحليلات البيانية">${lang === 'ar' ? 'التحليلات البيانية' : 'ANALYSES GRAPHIQUES'}</h3>
            </div>
            
            <div class="charts-grid">
                <div class="chart-card" style="box-shadow:0 2px 12px rgba(28,75,45,0.08);transition:box-shadow 0.2s ease;"
                     onmouseenter="this.style.boxShadow='0 8px 24px rgba(28,75,45,0.14)'"
                     onmouseleave="this.style.boxShadow='0 2px 12px rgba(28,75,45,0.08)'">
                    <div class="chart-header"><h3 data-fr="Pipeline des statuts" data-ar="تدفق الحالات">${lang === 'ar' ? 'تدفق الحالات' : 'Pipeline des statuts'}</h3></div>
                    <div class="chart-container"><canvas id="chart-recensement-pipeline"></canvas></div>
                </div>
                <div class="chart-card" style="box-shadow:0 2px 12px rgba(28,75,45,0.08);transition:box-shadow 0.2s ease;"
                     onmouseenter="this.style.boxShadow='0 8px 24px rgba(28,75,45,0.14)'"
                     onmouseleave="this.style.boxShadow='0 2px 12px rgba(28,75,45,0.08)'">
                    <div class="chart-header"><h3 data-fr="Répartition par Statut" data-ar="توزيع حسب الحالة">${lang === 'ar' ? 'توزيع حسب الحالة' : 'Répartition par Statut'}</h3></div>
                    <div class="chart-container"><canvas id="chart-recensement-statuts"></canvas></div>
                </div>
            </div>
        </div>`;

    let _unsubscribe = null;

    /**
     * Initializes the recensement page
     */
    const init = () => {
        // Unsubscribe any previous listener before re-subscribing
        if (_unsubscribe) { _unsubscribe(); _unsubscribe = null; }

        const slot = document.getElementById('g9-page-content');
        if (slot) {
            slot.innerHTML = _buildHTML(FilterState.getState().lang || 'fr');
            requestAnimationFrame(() => { render(); });
        }
        _unsubscribe = FilterState.subscribe(render);
    };

    return { init, render, getExtraFiltersHTML, bindExtraFilterEvents };
})();