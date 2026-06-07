/**
 * Overview Page Module
 * Handles data fetching and rendering for the main dashboard overview
 */
const OverviewPage = (() => {
    /**
     * Helper to safely update KPI element text content and dynamic labels
     */
    const updateKpi = (elementId, item, lang) => {
        const el = document.getElementById(elementId);
        if (el) {
            el.textContent = (lang === 'ar' ? item.value_ar : item.value_fr) ?? '';
        }
    };

    /**
     * Renders the overview page by fetching data and updating the DOM
     */
    const render = async () => {
        try {
            const filters = FilterState.getState();
            const lang = filters.lang || 'fr';

            // Fetch all overview data in parallel
            const [kpisResponse] = await Promise.all([
                ApiService.fetchData('/overview/kpis', filters)
            ]);

            // Update KPIs
            if (kpisResponse && kpisResponse.items) {
                const kpiMap = {
                    'total_exploitations': 'kpi-overview-1',
                    'total_exploitants': 'kpi-overview-2',
                    'total_sau_ha': 'kpi-overview-3',
                    'pct_irrigue': 'kpi-overview-4',
                    'pct_valide': 'kpi-overview-5',
                    'pct_femmes': 'kpi-overview-6',
                    'total_campagnes': 'kpi-overview-7',
                    'total_ovins': 'kpi-overview-8'
                };
                kpisResponse.items.forEach(item => {
                    const elementId = kpiMap[item.key];
                    if (elementId) {
                        updateKpi(elementId, item, lang);
                    }
                });

                // Add note about the active campaign
                if (kpisResponse.meta && kpisResponse.meta.campaign_year) {
                    const noteEl = document.getElementById('implicit-campaign-note');
                    if (noteEl) {
                        const name = lang === 'ar' ? kpisResponse.meta.campaign_name_ar : kpisResponse.meta.campaign_name_fr;
                        if (kpisResponse.meta.implicit_campaign) {
                            noteEl.textContent = lang === 'ar' ? `البيانات من الحملة الأخيرة (${name} - ${kpisResponse.meta.campaign_year})` : `Données de la dernière campagne (${name} - ${kpisResponse.meta.campaign_year})`;
                        } else {
                            noteEl.textContent = lang === 'ar' ? `حملة: ${name} (${kpisResponse.meta.campaign_year})` : `Campagne: ${name} (${kpisResponse.meta.campaign_year})`;
                        }
                    }
                }
            }


        } catch (e) { console.error('Overview Render Error:', e); }
    };

    /**
     * Interface methods
     */
    const getExtraFiltersHTML = (lang) => '';
    const bindExtraFilterEvents = () => { };

    const _buildHTML = (lang) => {
        const kpis = [
            { id: 'kpi-overview-1', label_fr: 'Total Exploitations', label_ar: 'إجمالي المستثمرات' },
            { id: 'kpi-overview-2', label_fr: 'Total Exploitants', label_ar: 'إجمالي الفلاحين' },
            { id: 'kpi-overview-3', label_fr: 'SAU Totale (Ha)', label_ar: 'المساحة الزراعية (هكتار)' },
            { id: 'kpi-overview-4', label_fr: '% Surface Irriguée', label_ar: '% مساحة مسقية' },
            { id: 'kpi-overview-5', label_fr: 'Taux Recensement', label_ar: 'نسبة الإحصاء' },
            { id: 'kpi-overview-6', label_fr: '% Exploitantes Agricoles', label_ar: '% مستثمرات فلاحية' },
            { id: 'kpi-overview-7', label_fr: 'Campagnes statistiques', label_ar: 'الحملات الإحصائية' },
            { id: 'kpi-overview-8', label_fr: 'Ovins', label_ar: 'الأغنام' },
        ];

        const renderKpiCard = (k) => `
            <div class="g9-kpi-card">
                <div class="g9-kpi-value" id="${k.id}">—</div>
                <div class="g9-kpi-label" data-fr="${k.label_fr}" data-ar="${k.label_ar}">
                    ${lang === 'ar' ? k.label_ar : k.label_fr}
                </div>
            </div>`;

        return `
        <div class="stat-card g9-section-group" style="padding:20px 24px; margin-bottom:24px;">
            <div style="border-bottom:2px solid rgba(212,175,55,0.3); padding-bottom:12px; margin-bottom:16px; display:flex; justify-content:space-between; align-items:flex-end;">
                <h3 style="color:var(--primary-dark); font-size:14px; font-weight:700; text-transform:uppercase; letter-spacing:0.5px; margin:0;"
                    data-fr="INDICATEURS CLÉS" data-ar="المؤشرات الرئيسية">${lang === 'ar' ? 'المؤشرات الرئيسية' : 'INDICATEURS CLÉS'}</h3>
                <span id="implicit-campaign-note" style="font-size:12px; color:var(--text-secondary); font-style:italic;"></span>
            </div>
            <div class="g9-stats-grid">
                ${kpis.map(renderKpiCard).join('')}
            </div>
        </div>`;
    };

    let _unsubscribe = null;

    /**
     * Initializes the overview page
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