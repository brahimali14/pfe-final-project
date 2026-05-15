/**
 * Cheptel Page Module
 * Handles data fetching and rendering for the Cheptel section
 */
const CheptelPage = (() => {
    // Local filters for this module
    const localFilters = { espece: null };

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
     * Renders the cheptel page by fetching data and updating the DOM
     */
    const render = async () => {
        try {
            const globalFilters = FilterState.getState();
            const filters = { ...globalFilters, ...localFilters };
            const lang = filters.lang || 'fr';

            // Fetch data
            const [kpis, distribution, bovins, aviculture, apiculture] = await Promise.all([
                ApiService.fetchData('/cheptel/kpis', filters),
                ApiService.fetchData('/cheptel/by-species', filters),
                ApiService.fetchData('/cheptel/bovins', filters),
                ApiService.fetchData('/cheptel/aviculture', filters),
                ApiService.fetchData('/cheptel/apiculture', filters)
            ]);

            // Update KPIs
            if (kpis && kpis.items) {
                const kpiMap = {
                    'total_ovins':    'kpi-cheptel-1',
                    'total_bovins':   'kpi-cheptel-2',
                    'total_camelins': 'kpi-cheptel-3',
                    'total_ruches':   'kpi-cheptel-4',
                    'total_volailles':'kpi-cheptel-5'
                };
                kpis.items.forEach(it => {
                    const elementId = kpiMap[it.key];
                    if (elementId) {
                        updateKpi(elementId, it, lang);
                    }
                });
            }

            // Render Chart: Distribution (Pie)
            ChartFactory.create('chart-cheptel-dist', {
                type: 'pie',
                data: {
                    labels: lang === 'ar' ? (distribution?.labels_ar || distribution?.labels || []) : (distribution?.labels || []),
                    datasets: [{
                        data: distribution?.data || [],
                        backgroundColor: ['#1C4B2D', '#D4AF37', '#8B4513', '#28a745', '#dc3545']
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

            // Render Chart: Bovins (Bar)
            ChartFactory.create('chart-cheptel-bovins', {
                type: 'bar',
                data: {
                    labels: lang === 'ar' ? (bovins?.labels_ar || bovins?.labels || []) : (bovins?.labels || []),
                    datasets: [{ 
                        label: lang === 'ar' ? 'أبقار' : 'Bovins', 
                        data: bovins?.data || [], 
                        backgroundColor: '#D4AF37',
                        barPercentage: 0.5,
                        categoryPercentage: 0.6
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

            // Render Chart: Aviculture (Bar)
            ChartFactory.create('chart-cheptel-aviculture', {
                type: 'bar',
                data: {
                    labels: lang === 'ar' ? (aviculture?.labels_ar || aviculture?.labels || []) : (aviculture?.labels || []),
                    datasets: [
                        { label: lang === 'ar' ? 'بيض' : 'Ponte', data: aviculture?.data || [], backgroundColor: '#D4AF37' },
                        { label: lang === 'ar' ? 'لحم' : 'Chair', data: aviculture?.data2 || [], backgroundColor: '#1C4B2D' }
                    ]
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

            // Render Chart: Apiculture (Horizontal Bar)
            ChartFactory.create('chart-cheptel-apiculture', {
                type: 'bar',
                data: {
                    labels: lang === 'ar' ? (apiculture?.labels_ar || apiculture?.labels || []) : (apiculture?.labels || []),
                    datasets: [
                        { label: lang === 'ar' ? 'إجمالي الخلايا' : 'Total ruches', data: apiculture?.data || [], backgroundColor: '#D4AF37' },
                        { label: lang === 'ar' ? 'الخلايا الممتلئة' : 'Ruches pleines', data: apiculture?.data2 || [], backgroundColor: '#1C4B2D' }
                    ]
                },
                options: { 
                    indexAxis: 'y',
                    responsive: true, 
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: true, position: 'bottom' },
                        title: { display: false }
                    }
                }
            });
        } catch (e) { 
            console.error('Error rendering cheptel page:', e); 
        }
    };

    /**
     * Interface methods for extra filters
     */
    const getExtraFiltersHTML = (lang) => {
        const meta = App.getMetadata();
        const options = (meta.types_animaux || []).map(c => 
            `<option value="${c.id}" ${localFilters.espece == c.id ? 'selected' : ''}>
                ${lang === 'ar' ? c.name_ar : c.name_fr}
             </option>`
        ).join('');
        return `
        <div style="display:flex;flex-direction:column;gap:6px;min-width:180px;">
            <label style="font-size:11px;font-weight:700;color:var(--primary);text-transform:uppercase;letter-spacing:0.5px;">
                ${lang === 'ar' ? 'نوع الحيوان' : 'Espèce'}
            </label>
            <select id="filter-espece" class="g9-filter-select" 
                style="border:1px solid rgba(28,75,45,0.2);border-radius:15px;padding:10px 12px;font-size:13px;background:rgba(255,255,255,0.8);color:var(--primary-dark);cursor:pointer;font-family:inherit;transition:all 0.3s;"
                onmouseenter="this.style.borderColor='rgba(28,75,45,0.5)';this.style.boxShadow='0 0 0 3px rgba(28,75,45,0.08)'"
                onmouseleave="this.style.borderColor='rgba(28,75,45,0.2)';this.style.boxShadow='none'">
                <option value="">${lang === 'ar' ? 'الكل' : 'Tous'}</option>
                ${options}
            </select>
        </div>`;
    };

    const bindExtraFilterEvents = () => {
        const el = document.getElementById('filter-espece');
        if (el) el.addEventListener('change', e => { 
            localFilters.espece = e.target.value || null; 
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
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-cheptel-1">—</div><div class="g9-kpi-icon"><i class="fas fa-paw"></i></div></div>
                    <div class="g9-kpi-label" data-fr="Ovins" data-ar="أغنام">${lang === 'ar' ? 'أغنام' : 'Ovins'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-cheptel-2">—</div><div class="g9-kpi-icon"><i class="fas fa-paw"></i></div></div>
                    <div class="g9-kpi-label" data-fr="Bovins" data-ar="أبقار">${lang === 'ar' ? 'أبقار' : 'Bovins'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-cheptel-3">—</div><div class="g9-kpi-icon"><i class="fas fa-paw"></i></div></div>
                    <div class="g9-kpi-label" data-fr="Camelins" data-ar="إبل">${lang === 'ar' ? 'إبل' : 'Camelins'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-cheptel-4">—</div><div class="g9-kpi-icon"><i class="fas fa-paw"></i></div></div>
                    <div class="g9-kpi-label" data-fr="Ruches" data-ar="خلايا النحل">${lang === 'ar' ? 'خلايا النحل' : 'Ruches'}</div>
                </div>
                <div class="g9-kpi-card">
                    <div class="g9-kpi-header"><div class="g9-kpi-value" id="kpi-cheptel-5">—</div><div class="g9-kpi-icon"><i class="fas fa-paw"></i></div></div>
                    <div class="g9-kpi-label" data-fr="Volailles" data-ar="دواجن">${lang === 'ar' ? 'دواجن' : 'Volailles'}</div>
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
                <div class="chart-card" id="card-cheptel-dist" style="box-shadow:0 2px 12px rgba(28,75,45,0.08);transition:box-shadow 0.2s ease;"
                     onmouseenter="this.style.boxShadow='0 8px 24px rgba(28,75,45,0.14)'"
                     onmouseleave="this.style.boxShadow='0 2px 12px rgba(28,75,45,0.08)'">
                    <div class="chart-header"><h3 data-fr="Distribution du Cheptel" data-ar="توزيع القطيع">${lang === 'ar' ? 'توزيع القطيع' : 'Distribution du Cheptel'}</h3></div>
                    <div class="chart-container"><canvas id="chart-cheptel-dist"></canvas></div>
                </div>
                <div class="chart-card" id="card-cheptel-bovins" style="box-shadow:0 2px 12px rgba(28,75,45,0.08);transition:box-shadow 0.2s ease;"
                     onmouseenter="this.style.boxShadow='0 8px 24px rgba(28,75,45,0.14)'"
                     onmouseleave="this.style.boxShadow='0 2px 12px rgba(28,75,45,0.08)'">
                    <div class="chart-header"><h3 data-fr="Bovins par catégorie" data-ar="الأبقار حسب الفئة">${lang === 'ar' ? 'الأبقار حسب الفئة' : 'Bovins par catégorie'}</h3></div>
                    <div class="chart-container"><canvas id="chart-cheptel-bovins"></canvas></div>
                </div>
            </div>
            
            <div class="charts-grid" style="margin-top:20px;">
                <div class="chart-card" id="card-cheptel-aviculture" style="box-shadow:0 2px 12px rgba(28,75,45,0.08);transition:box-shadow 0.2s ease;"
                     onmouseenter="this.style.boxShadow='0 8px 24px rgba(28,75,45,0.14)'"
                     onmouseleave="this.style.boxShadow='0 2px 12px rgba(28,75,45,0.08)'">
                    <div class="chart-header"><h3 data-fr="Aviculture" data-ar="تربية الدواجن">${lang === 'ar' ? 'تربية الدواجن' : 'Aviculture'}</h3></div>
                    <div class="chart-container"><canvas id="chart-cheptel-aviculture"></canvas></div>
                </div>
                <div class="chart-card" id="card-cheptel-apiculture" style="box-shadow:0 2px 12px rgba(28,75,45,0.08);transition:box-shadow 0.2s ease;"
                     onmouseenter="this.style.boxShadow='0 8px 24px rgba(28,75,45,0.14)'"
                     onmouseleave="this.style.boxShadow='0 2px 12px rgba(28,75,45,0.08)'">
                    <div class="chart-header"><h3 data-fr="Apiculture" data-ar="تربية النحل">${lang === 'ar' ? 'تربية النحل' : 'Apiculture'}</h3></div>
                    <div class="chart-container"><canvas id="chart-cheptel-apiculture"></canvas></div>
                </div>
            </div>
        </div>`;

    let _unsubscribe = null;

    /**
     * Initializes the cheptel page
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