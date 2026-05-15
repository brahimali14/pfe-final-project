/**
 * Cultures Page Module
 * Handles data fetching and rendering for the Cultures & Superficies section
 */
const CulturesPage = (() => {
    // Local filters for this module
    const localFilters = {
        categorie_id: null,
        intrants: null
    };

    // Helper to safely update KPI element text content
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
     * Renders the cultures page by fetching data and updating the DOM
     */
    const render = async () => {
        try {
            // Get current global filters and merge with local filters
            const globalFilters = FilterState.getState();
            const filters = { ...globalFilters, ...localFilters };
            const lang = filters.lang || 'fr';

            // Fetch all cultures data in parallel
            const [
                kpisResponse,
                top10Response,
                arbresResponse,
                intrantsResponse,
                irrigueSecResponse
            ] = await Promise.all([
                ApiService.fetchData('/cultures/kpis', filters),
                ApiService.fetchData('/cultures/top10', filters),
                ApiService.fetchData('/cultures/arbres', filters),
                ApiService.fetchData('/cultures/intrants', filters),
                ApiService.fetchData('/cultures/irrigue-sec', filters)
            ]);

            // Update KPIs
            if (kpisResponse && kpisResponse.items) {
                const kpiMap = {
                    'total_cereales_ha': 'kpi-cultures-1',
                    'ble_dur_ha': 'kpi-cultures-2',
                    'pct_semences_certifiees': 'kpi-cultures-3',
                    'total_arbres_fruitiers': 'kpi-cultures-4',
                    'maraichage_ha': 'kpi-cultures-5'
                };

                kpisResponse.items.forEach(item => {
                    const elementId = kpiMap[item.key];
                    if (elementId) {
                        updateKpi(elementId, item, lang);
                    }
                });
            }


            // Render Chart: Top Cultures (Horizontal Bar)
            ChartFactory.create('chart-cultures-top10', {
                type: 'bar',
                data: {
                    labels: lang === 'ar' ? (top10Response?.labels_ar || top10Response?.labels || []) : (top10Response?.labels || []),
                    datasets: [{
                        label: top10Response?.unit || '',
                        data: top10Response?.data || [],
                        backgroundColor: 'rgba(74,124,89,0.65)',
                        borderColor: 'rgba(75, 192, 192, 1)',
                        borderWidth: 1
                    }]
                },
                options: {
                    indexAxis: 'y',
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        x: { beginAtZero: true },
                        y: { beginAtZero: true }
                    },
                    plugins: {
                        legend: { display: false },
                        title: { display: false }
                    }
                }
            });

            // Render Chart: Arbres (Doughnut)
            ChartFactory.create('chart-cultures-arbres', {
                type: 'doughnut',
                data: {
                    labels: lang === 'ar' ? (arbresResponse?.labels_ar || arbresResponse?.labels || []) : (arbresResponse?.labels || []),
                    datasets: [{
                        data: arbresResponse?.data || [],
                        backgroundColor: [
                            'rgba(255, 99, 132, 0.6)',
                            'rgba(54, 162, 235, 0.6)',
                            'rgba(255, 206, 86, 0.6)',
                            'rgba(74,124,89,0.65)',
                            'rgba(212,175,55,0.65)',
                            'rgba(139,69,19,0.65)'
                        ],
                        borderColor: [
                            'rgba(255, 99, 132, 1)',
                            'rgba(54, 162, 235, 1)',
                            'rgba(255, 206, 86, 1)',
                            'rgba(75, 192, 192, 1)',
                            'rgba(153, 102, 255, 1)',
                            'rgba(255, 159, 64, 1)'
                        ],
                        borderWidth: 1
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

            // Render Chart: Intrants (Horizontal Bar)
            ChartFactory.create('chart-cultures-intrants', {
                type: 'bar',
                data: {
                    labels: lang === 'ar' ? (intrantsResponse?.labels_ar || intrantsResponse?.labels || []) : (intrantsResponse?.labels || []),
                    datasets: [{
                        label: intrantsResponse?.unit || '',
                        data: intrantsResponse?.data || [],
                        backgroundColor: 'rgba(212,175,55,0.65)',
                        borderColor: 'rgba(153, 102, 255, 1)',
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    indexAxis: 'y',
                    scales: {
                        x: { beginAtZero: true },
                        y: { beginAtZero: true }
                    },
                    plugins: {
                        legend: { display: false },
                        title: { display: false }
                    }
                }
            });



            // Render Chart: Irrigue vs Sec (Stacked/Grouped Bar)
            ChartFactory.create('chart-cultures-irrigue-sec', {
                type: 'bar',
                data: {
                    labels: lang === 'ar' ? (irrigueSecResponse?.labels_ar || irrigueSecResponse?.labels || []) : (irrigueSecResponse?.labels || []),
                    datasets: [
                        {
                            label: lang === 'ar' ? 'مطرية' : 'Sec',
                            data: irrigueSecResponse?.data || [],
                            backgroundColor: 'rgba(74,124,89,0.75)',
                            borderColor: 'rgba(255, 206, 86, 1)',
                            borderWidth: 1
                        },
                        {
                            label: lang === 'ar' ? 'مسقية' : 'Irrigué',
                            data: irrigueSecResponse?.data2 || [],
                            backgroundColor: 'rgba(41,128,185,0.75)',
                            borderColor: 'rgba(54, 162, 235, 1)',
                            borderWidth: 1
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        x: { beginAtZero: true },
                        y: { beginAtZero: true }
                    },
                    plugins: {
                        legend: { display: true, position: 'bottom' },
                        title: { display: false }
                    }
                }
            });
        } catch (error) {
            console.error('Error rendering cultures page:', error);
        }
    };

    /**
     * Interface methods for extra filters
     */
    const getExtraFiltersHTML = (lang) => {
        const meta = App.getMetadata();
        const options = (meta.categories_cultures || []).map(c => 
            `<option value="${c.id}" ${localFilters.categorie_id == c.id ? 'selected' : ''}>
                ${lang === 'ar' ? c.name_ar : c.name_fr}
             </option>`
        ).join('');
        return `
        <div style="display:flex;flex-direction:column;gap:6px;min-width:180px;">
            <label style="font-size:11px;font-weight:700;color:var(--primary);text-transform:uppercase;letter-spacing:0.5px;">
                ${lang === 'ar' ? 'فئة المحصول' : 'Catégorie de culture'}
            </label>
            <select id="filter-categorie" class="g9-filter-select"
                style="border:1px solid rgba(28,75,45,0.2);border-radius:15px;padding:10px 12px;font-size:13px;background:rgba(255,255,255,0.8);color:var(--primary-dark);cursor:pointer;font-family:inherit;transition:all 0.3s;"
                onmouseenter="this.style.borderColor='rgba(28,75,45,0.5)';this.style.boxShadow='0 0 0 3px rgba(28,75,45,0.08)'"
                onmouseleave="this.style.borderColor='rgba(28,75,45,0.2)';this.style.boxShadow='none'">
                <option value="">${lang === 'ar' ? 'كل الفئات' : 'Toutes les catégories'}</option>
                ${options}
            </select>
        </div>`;
    };

    const bindExtraFilterEvents = () => {
        const filterCategorie = document.getElementById('filter-categorie');
        if (filterCategorie) {
            filterCategorie.addEventListener('change', (e) => {
                localFilters.categorie_id = e.target.value ? parseInt(e.target.value) : null;
                render(); // Re-render this page only
            });
        }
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
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-cultures-1">—</div><div class="g9-kpi-icon"><i class="fas fa-seedling"></i></div></div>
                    <div class="g9-kpi-label" data-fr="Surface Céréales (Ha)" data-ar="مساحة الحبوب (هكتار)">${lang === 'ar' ? 'مساحة الحبوب (هكتار)' : 'Surface Céréales (Ha)'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-cultures-2">—</div><div class="g9-kpi-icon"><i class="fas fa-leaf"></i></div></div>
                    <div class="g9-kpi-label" data-fr="Surface Blé dur (Ha)" data-ar="مساحة القمح الصلب (هكتار)">${lang === 'ar' ? 'مساحة القمح الصلب (هكتار)' : 'Surface Blé dur (Ha)'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-cultures-3">—</div><div class="g9-kpi-icon"><i class="fas fa-shield-halved"></i></div></div>
                    <div class="g9-kpi-label" data-fr="% Semences Certifiées" data-ar="% بذور معتمدة">${lang === 'ar' ? '% بذور معتمدة' : '% Semences Certifiées'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-cultures-4">—</div><div class="g9-kpi-icon"><i class="fas fa-mountain"></i></div></div>
                    <div class="g9-kpi-label" data-fr="Total Arbres Fruitiers" data-ar="إجمالي الأشجار المثمرة">${lang === 'ar' ? 'إجمالي الأشجار المثمرة' : 'Total Arbres Fruitiers'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-cultures-5">—</div><div class="g9-kpi-icon"><i class="fas fa-seedling"></i></div></div>
                    <div class="g9-kpi-label" data-fr="Surface Maraîchage (Ha)" data-ar="مساحة الخضروات (هكتار)">${lang === 'ar' ? 'مساحة الخضروات (هكتار)' : 'Surface Maraîchage (Ha)'}</div>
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
                    <div class="chart-header"><h3 data-fr="Top Cultures (Hectares)" data-ar="أهم المحاصيل (هكتار)">${lang === 'ar' ? 'أهم المحاصيل (هكتار)' : 'Top Cultures (Hectares)'}</h3></div>
                    <div class="chart-container"><canvas id="chart-cultures-top10"></canvas></div>
                </div>
                <div class="chart-card" style="box-shadow:0 2px 12px rgba(28,75,45,0.08);transition:box-shadow 0.2s ease;"
                     onmouseenter="this.style.boxShadow='0 8px 24px rgba(28,75,45,0.14)'"
                     onmouseleave="this.style.boxShadow='0 2px 12px rgba(28,75,45,0.08)'">
                    <div class="chart-header"><h3 data-fr="Répartition Arbres Fruitiers" data-ar="توزيع الأشجار المثمرة">${lang === 'ar' ? 'توزيع الأشجار المثمرة' : 'Répartition Arbres Fruitiers'}</h3></div>
                    <div class="chart-container"><canvas id="chart-cultures-arbres"></canvas></div>
                </div>
                <div class="chart-card" style="box-shadow:0 2px 12px rgba(28,75,45,0.08);transition:box-shadow 0.2s ease;"
                     onmouseenter="this.style.boxShadow='0 8px 24px rgba(28,75,45,0.14)'"
                     onmouseleave="this.style.boxShadow='0 2px 12px rgba(28,75,45,0.08)'">
                    <div class="chart-header"><h3 data-fr="Adoption des Intrants (%)" data-ar="استخدام المدخلات الفلاحية (%)">${lang === 'ar' ? 'استخدام المدخلات الفلاحية (%)' : 'Adoption des Intrants (%)'}</h3></div>
                    <div class="chart-container"><canvas id="chart-cultures-intrants"></canvas></div>
                </div>
                <div class="chart-card" style="box-shadow:0 2px 12px rgba(28,75,45,0.08);transition:box-shadow 0.2s ease;"
                     onmouseenter="this.style.boxShadow='0 8px 24px rgba(28,75,45,0.14)'"
                     onmouseleave="this.style.boxShadow='0 2px 12px rgba(28,75,45,0.08)'">
                    <div class="chart-header"><h3 data-fr="Cultures irriguées vs pluviales (Hectares)" data-ar="المحاصيل المسقية مقابل المطرية (هكتار)">${lang === 'ar' ? 'المحاصيل المسقية مقابل المطرية (هكتار)' : 'Cultures irriguées vs pluviales (Hectares)'}</h3></div>
                    <div class="chart-container"><canvas id="chart-cultures-irrigue-sec"></canvas></div>
                </div>
            </div>
        </div>`;

    let _unsubscribe = null;

    /**
     * Initializes the cultures page
     */
    const init = () => {
        // Unsubscribe any previous listener before re-subscribing
        if (_unsubscribe) { _unsubscribe(); _unsubscribe = null; }

        const slot = document.getElementById('g9-page-content');
        if (slot) {
            slot.innerHTML = _buildHTML(FilterState.getState().lang || 'fr');
            // Ensure canvases are rendered before calling ChartFactory
            requestAnimationFrame(() => {
                render();
            });
        }
        // Subscribe to global filter changes
        _unsubscribe = FilterState.subscribe(render);
    };

    // Public API
    return {
        init,
        render,
        getExtraFiltersHTML,
        bindExtraFilterEvents
    };
})();