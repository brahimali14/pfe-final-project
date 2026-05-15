/**
 * Infrastructure Page Module
 * Handles data fetching and rendering for the Infrastructure & Matériels section
 */
const InfrastructurePage = (() => {
    // Local filters for this module
    const localFilters = { type_materiel_id: null, type_batiment_id: null };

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
     * Renders the infrastructure page by fetching data and updating the DOM
     */
    const render = async () => {
        try {
            const globalFilters = FilterState.getState();
            const filters = { ...globalFilters, ...localFilters };
            const lang = filters.lang || 'fr';

            // Fetch data
            const [kpis, batiments, materiels, energie, internet] = await Promise.all([
                ApiService.fetchData('/infrastructure/kpis', filters),
                ApiService.fetchData('/infrastructure/batiments', filters),
                ApiService.fetchData('/infrastructure/materiels', filters),
                ApiService.fetchData('/infrastructure/energie', filters),
                ApiService.fetchData('/infrastructure/internet', filters)
            ]);

            // Update KPIs
            if (kpis && kpis.items) {
                const kpiMap = {
                    'pct_electricite': 'kpi-infra-1',
                    'pct_tracteur':    'kpi-infra-2',
                    'total_materiels': 'kpi-infra-3',
                    'batiments_m2':    'kpi-infra-4',
                    'pct_internet':    'kpi-infra-5'
                };
                kpis.items.forEach(it => {
                    const elementId = kpiMap[it.key];
                    if (elementId) {
                        updateKpi(elementId, it, lang);
                    }
                });
            }

            // Render Chart: Distribution des Bâtiments (Bar)
            ChartFactory.create('chart-infra-batiments', {
                type: 'bar',
                data: {
                    labels: lang === 'ar' ? (batiments?.labels_ar || batiments?.labels || []) : (batiments?.labels || []),
                    datasets: [{ 
                        label: lang === 'ar' ? 'المباني' : 'Bâtiments', 
                        data: batiments?.data || [], 
                        backgroundColor: '#1C4B2D' 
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

            // Render Chart: Matériels Agricoles (Horizontal Bar)
            ChartFactory.create('chart-infra-materiels', {
                type: 'bar',
                data: {
                    labels: lang === 'ar' ? (materiels?.labels_ar || materiels?.labels || []) : (materiels?.labels || []),
                    datasets: [{ 
                        label: lang === 'ar' ? 'العتاد' : 'Matériels', 
                        data: materiels?.data || [], 
                        backgroundColor: '#D4AF37' 
                    }]
                },
                options: { 
                    indexAxis: 'y',
                    responsive: true, 
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false },
                        title: { display: false }
                    }
                }
            });

            // Render Chart: Accès Électricité (Doughnut)
            ChartFactory.create('chart-infra-energie', {
                type: 'doughnut',
                data: {
                    labels: lang === 'ar' ? (energie?.labels_ar || energie?.labels || []) : (energie?.labels || []),
                    datasets: [{ 
                        data: energie?.data || [], 
                        backgroundColor: ['#1C4B2D', '#dc3545'] 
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

            // Render Chart: Accès Internet (Doughnut)
            ChartFactory.create('chart-infra-internet', {
                type: 'doughnut',
                data: {
                    labels: lang === 'ar' ? (internet?.labels_ar || internet?.labels || []) : (internet?.labels || []),
                    datasets: [{ 
                        data: internet?.data || [], 
                        backgroundColor: ['#D4AF37', '#1C4B2D'] 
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
            console.error('Error rendering infrastructure page:', e); 
        }
    };

    /**
     * Interface methods for extra filters
     */
    const getExtraFiltersHTML = (lang) => {
        const meta = App.getMetadata();
        const options = (meta.types_materiels || []).map(c => 
            `<option value="${c.id}" ${localFilters.type_materiel_id == c.id ? 'selected' : ''}>
                ${lang === 'ar' ? c.name_ar : c.name_fr}
             </option>`
        ).join('');

        return `
        <div style="display:flex;flex-direction:column;gap:6px;min-width:160px;">
            <label style="font-size:11px;font-weight:700;color:var(--primary);text-transform:uppercase;letter-spacing:0.5px;">
                ${lang === 'ar' ? 'نوع العتاد' : 'Matériel'}
            </label>
            <select id="filter-materiel" class="g9-filter-select"
                style="border:1px solid rgba(28,75,45,0.2);border-radius:15px;padding:10px 12px;font-size:13px;background:rgba(255,255,255,0.8);color:var(--primary-dark);cursor:pointer;font-family:inherit;transition:all 0.3s;"
                onmouseenter="this.style.borderColor='rgba(28,75,45,0.5)';this.style.boxShadow='0 0 0 3px rgba(28,75,45,0.08)'"
                onmouseleave="this.style.borderColor='rgba(28,75,45,0.2)';this.style.boxShadow='none'">
                <option value="">${lang === 'ar' ? 'الكل' : 'Tous'}</option>
                ${options}
            </select>
        </div>`;
    };

    const bindExtraFilterEvents = () => {
        const el = document.getElementById('filter-materiel');
        if (el) el.addEventListener('change', e => { 
            localFilters.type_materiel_id = e.target.value || null; 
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
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-infra-1">—</div><div class="g9-kpi-icon"><i class="fas fa-sun"></i></div></div>
                    <div class="g9-kpi-label" data-fr="% Électricité" data-ar="% كهرباء">${lang === 'ar' ? '% كهرباء' : '% Électricité'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-infra-2">—</div><div class="g9-kpi-icon"><i class="fas fa-tractor"></i></div></div>
                    <div class="g9-kpi-label" data-fr="% Tracteurs" data-ar="% جرارات">${lang === 'ar' ? '% جرارات' : '% Tracteurs'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-infra-3">—</div><div class="g9-kpi-icon"><i class="fas fa-briefcase"></i></div></div>
                    <div class="g9-kpi-label" data-fr="Total Matériels" data-ar="إجمالي العتاد">${lang === 'ar' ? 'إجمالي العتاد' : 'Total Matériels'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-infra-4">—</div><div class="g9-kpi-icon"><i class="fas fa-warehouse"></i></div></div>
                    <div class="g9-kpi-label" data-fr="Bâtiments (m²)" data-ar="مساحة المباني (م²)">${lang === 'ar' ? 'مساحة المباني (م²)' : 'Bâtiments (m²)'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-infra-5">—</div><div class="g9-kpi-icon"><i class="fas fa-globe"></i></div></div>
                    <div class="g9-kpi-label" data-fr="% Accès Internet" data-ar="% وصول للإنترنت">${lang === 'ar' ? '% وصول للإنترنت' : '% Accès Internet'}</div>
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
                    <div class="chart-header"><h3 data-fr="Distribution des Bâtiments" data-ar="توزيع المباني">${lang === 'ar' ? 'توزيع المباني' : 'Distribution des Bâtiments'}</h3></div>
                    <div class="chart-container"><canvas id="chart-infra-batiments"></canvas></div>
                </div>
                <div class="chart-card" style="box-shadow:0 2px 12px rgba(28,75,45,0.08);transition:box-shadow 0.2s ease;"
                     onmouseenter="this.style.boxShadow='0 8px 24px rgba(28,75,45,0.14)'"
                     onmouseleave="this.style.boxShadow='0 2px 12px rgba(28,75,45,0.08)'">
                    <div class="chart-header"><h3 data-fr="Matériels Agricoles" data-ar="العتاد الفلاحي">${lang === 'ar' ? 'العتاد الفلاحي' : 'Matériels Agricoles'}</h3></div>
                    <div class="chart-container"><canvas id="chart-infra-materiels"></canvas></div>
                </div>
            </div>
            <div class="charts-grid" style="margin-top:20px;">
                <div class="chart-card" style="box-shadow:0 2px 12px rgba(28,75,45,0.08);transition:box-shadow 0.2s ease;"
                     onmouseenter="this.style.boxShadow='0 8px 24px rgba(28,75,45,0.14)'"
                     onmouseleave="this.style.boxShadow='0 2px 12px rgba(28,75,45,0.08)'">
                    <div class="chart-header"><h3 data-fr="Accès Électricité" data-ar="الوصول إلى الكهرباء">${lang === 'ar' ? 'الوصول إلى الكهرباء' : 'Accès Électricité'}</h3></div>
                    <div class="chart-container"><canvas id="chart-infra-energie"></canvas></div>
                </div>
                <div class="chart-card" style="box-shadow:0 2px 12px rgba(28,75,45,0.08);transition:box-shadow 0.2s ease;"
                     onmouseenter="this.style.boxShadow='0 8px 24px rgba(28,75,45,0.14)'"
                     onmouseleave="this.style.boxShadow='0 2px 12px rgba(28,75,45,0.08)'">
                    <div class="chart-header"><h3 data-fr="Accès Internet" data-ar="الوصول إلى الإنترنت">${lang === 'ar' ? 'الوصول إلى الإنترنت' : 'Accès Internet'}</h3></div>
                    <div class="chart-container"><canvas id="chart-infra-internet"></canvas></div>
                </div>
            </div>
        </div>`;

    let _unsubscribe = null;

    /**
     * Initializes the infrastructure page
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