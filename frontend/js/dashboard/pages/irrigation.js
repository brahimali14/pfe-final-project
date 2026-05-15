/**
 * Irrigation Page Module
 * Handles data fetching and rendering for the irrigation section
 */
const IrrigationPage = (() => {
    // Local filters for this module
    const localFilters = { type_source_id: null, has_ouvrages: null };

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
     * Renders the irrigation page by fetching data and updating the DOM
     */
    const render = async () => {
        try {
            const globalFilters = FilterState.getState();
            const filters = { ...globalFilters, ...localFilters };
            const lang = filters.lang || 'fr';

            // Fetch data
            const [kpis, byMode, sources, ouvrages] = await Promise.all([
                ApiService.fetchData('/irrigation/kpis', filters),
                ApiService.fetchData('/irrigation/by-mode', filters),
                ApiService.fetchData('/irrigation/sources', filters),
                ApiService.fetchData('/irrigation/ouvrages', filters)
            ]);

            // Update KPIs
            if (kpis && kpis.items) {
                const kpiMap = {
                    'surface_irriguee': 'kpi-irrigation-1',
                    'pct_sau_irriguee': 'kpi-irrigation-2',
                    'pct_drip':         'kpi-irrigation-3',
                    'total_ouvrages':   'kpi-irrigation-4',
                    'farms_irriguees':  'kpi-irrigation-5'
                };
                kpis.items.forEach(it => {
                    const elementId = kpiMap[it.key];
                    if (elementId) {
                        updateKpi(elementId, it, lang);
                    }
                });
            }

            // Chart 1: Irrigation by Mode (Doughnut)
            ChartFactory.create('chart-irrigation-by-mode', {
                type: 'doughnut',
                data: {
                    labels: lang === 'ar' ? (byMode?.labels_ar || byMode?.labels || []) : (byMode?.labels || []),
                    datasets: [{ 
                        data: byMode?.data || [], 
                        backgroundColor: ['#1C4B2D', '#D4AF37', '#2980b9', '#7f8c8d', '#27ae60'] 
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

            // Chart 2: Sources d'énergie (Pie)
            ChartFactory.create('chart-irrigation-sources', {
                type: 'pie',
                data: {
                    labels: lang === 'ar' ? (sources?.labels_ar || sources?.labels || []) : (sources?.labels || []),
                    datasets: [{ 
                        data: sources?.data || [], 
                        backgroundColor: ['#1C4B2D', '#D4AF37', '#2980b9', '#e74c3c'] 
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

            // Chart 3: Ouvrages hydrauliques (Bar)
            ChartFactory.create('chart-irrigation-ouvrages', {
                type: 'bar',
                data: {
                    labels: lang === 'ar' ? (ouvrages?.labels_ar || ouvrages?.labels || []) : (ouvrages?.labels || []),
                    datasets: [{ 
                        label: lang === 'ar' ? 'العدد' : 'Nombre', 
                        data: ouvrages?.data || [], 
                        backgroundColor: '#D4AF37' 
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

        } catch (e) { 
            console.error('Error rendering irrigation page:', e); 
        }
    };

    /**
     * Interface methods for extra filters
     */
    const getExtraFiltersHTML = (lang) => {
        const meta = App.getMetadata();
        const options = (meta.types_sources || []).map(c => 
            `<option value="${c.id}" ${localFilters.type_source_id == c.id ? 'selected' : ''}>
                ${lang === 'ar' ? c.name_ar : c.name_fr}
             </option>`
        ).join('');

        return `
        <div style="display:flex;flex-direction:column;gap:6px;min-width:160px;">
            <label style="font-size:11px;font-weight:700;color:var(--primary);text-transform:uppercase;letter-spacing:0.5px;">
                ${lang === 'ar' ? 'مصدر المياه' : 'Source d\'eau'}
            </label>
            <select id="filter-source" class="g9-filter-select"
                style="border:1px solid rgba(28,75,45,0.2);border-radius:15px;padding:10px 12px;font-size:13px;background:rgba(255,255,255,0.8);color:var(--primary-dark);cursor:pointer;font-family:inherit;transition:all 0.3s;"
                onmouseenter="this.style.borderColor='rgba(28,75,45,0.5)';this.style.boxShadow='0 0 0 3px rgba(28,75,45,0.08)'"
                onmouseleave="this.style.borderColor='rgba(28,75,45,0.2)';this.style.boxShadow='none'">
                <option value="">${lang === 'ar' ? 'كل المصادر' : 'Toutes les sources'}</option>
                ${options}
            </select>
        </div>`;
    };

    const bindExtraFilterEvents = () => {
        const el = document.getElementById('filter-source');
        if (el) el.addEventListener('change', e => { 
            localFilters.type_source_id = e.target.value || null; 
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
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-irrigation-1">—</div><div class="g9-kpi-icon"><i class="fas fa-water"></i></div></div>
                    <div class="g9-kpi-label" data-fr="Surface Irriguée" data-ar="مساحة مسقية">${lang === 'ar' ? 'مساحة مسقية' : 'Surface Irriguée'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-irrigation-2">—</div><div class="g9-kpi-icon"><i class="fas fa-chart-line"></i></div></div>
                    <div class="g9-kpi-label" data-fr="% SAU Irriguée" data-ar="% مساحة مسقية">${lang === 'ar' ? '% مساحة مسقية' : '% SAU Irriguée'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-irrigation-3">—</div><div class="g9-kpi-icon"><i class="fas fa-tint"></i></div></div>
                    <div class="g9-kpi-label" data-fr="% Drip" data-ar="% تقطير">${lang === 'ar' ? '% تقطير' : '% Drip'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-irrigation-4">—</div><div class="g9-kpi-icon"><i class="fas fa-warehouse"></i></div></div>
                    <div class="g9-kpi-label" data-fr="Total Ouvrages" data-ar="إجمالي المنشآت">${lang === 'ar' ? 'إجمالي المنشآت' : 'Total Ouvrages'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-irrigation-5">—</div><div class="g9-kpi-icon"><i class="fas fa-tractor"></i></div></div>
                    <div class="g9-kpi-label" data-fr="Fermes Irriguées" data-ar="مزارع مسقية">${lang === 'ar' ? 'مزارع مسقية' : 'Fermes Irriguées'}</div>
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
                    <div class="chart-header"><h3 data-fr="Irrigation par Mode" data-ar="توزيع وضع الري">${lang === 'ar' ? 'توزيع وضع الري' : 'Irrigation par Mode'}</h3></div>
                    <div class="chart-container"><canvas id="chart-irrigation-by-mode"></canvas></div>
                </div>
                <div class="chart-card" style="box-shadow:0 2px 12px rgba(28,75,45,0.08);transition:box-shadow 0.2s ease;"
                     onmouseenter="this.style.boxShadow='0 8px 24px rgba(28,75,45,0.14)'"
                     onmouseleave="this.style.boxShadow='0 2px 12px rgba(28,75,45,0.08)'">
                    <div class="chart-header"><h3 data-fr="Sources d'énergie" data-ar="مصادر الطاقة">${lang === 'ar' ? 'مصادر الطاقة' : "Sources d'énergie"}</h3></div>
                    <div class="chart-container"><canvas id="chart-irrigation-sources"></canvas></div>
                </div>
                <div class="chart-card" style="box-shadow:0 2px 12px rgba(28,75,45,0.08);transition:box-shadow 0.2s ease;"
                     onmouseenter="this.style.boxShadow='0 8px 24px rgba(28,75,45,0.14)'"
                     onmouseleave="this.style.boxShadow='0 2px 12px rgba(28,75,45,0.08)'">
                    <div class="chart-header"><h3 data-fr="Ouvrages Hydrauliques" data-ar="المنشآت المائية">${lang === 'ar' ? 'المنشآت المائية' : 'Ouvrages Hydrauliques'}</h3></div>
                    <div class="chart-container"><canvas id="chart-irrigation-ouvrages"></canvas></div>
                </div>
            </div>
        </div>`;

    let _unsubscribe = null;

    /**
     * Initializes the irrigation page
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