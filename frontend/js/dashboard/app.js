const App = (() => {
    'use strict';

    const CATEGORIES = [
        {
            id: 'cultures',
            hash: '#/cultures',
            icon: 'fa-seedling',
            color: '#4a7c59',
            label_fr: 'Cultures & Superficies',
            label_ar: 'المحاصيل والمساحات',
            module: () => CulturesPage
        },
        {
            id: 'cheptel',
            hash: '#/cheptel',
            icon: 'fa-paw',
            color: '#b8860b',
            label_fr: 'Cheptel',
            label_ar: 'الثروة الحيوانية',
            module: () => CheptelPage
        },
        {
            id: 'irrigation',
            hash: '#/irrigation',
            icon: 'fa-water',
            color: '#2980b9',
            label_fr: 'Irrigation & Eau',
            label_ar: 'الري والمياه',
            module: () => IrrigationPage
        },
        {
            id: 'infrastructure',
            hash: '#/infrastructure',
            icon: 'fa-tractor',
            color: '#7f8c8d',
            label_fr: 'Infrastructure',
            label_ar: 'البنية التحتية',
            module: () => InfrastructurePage
        },
        {
            id: 'exploitants',
            hash: '#/exploitants',
            icon: 'fa-users',
            color: '#8B4513',
            label_fr: 'Profil Exploitants',
            label_ar: 'ملف الفلاحين',
            module: () => ExploitantsPage
        },
        {
            id: 'recensement',
            hash: '#/recensement',
            icon: 'fa-clipboard-list',
            color: '#2c3e50',
            label_fr: 'Suivi Recensement',
            label_ar: 'متابعة الإحصاء',
            module: () => RecensementPage
        }
    ];

    let _currentCategoryId = null;
    let _metadata = { campagnes: [], wilayas: [], communes: [] };
    let _dashboardObserver = null;

    const _getLang = () => FilterState.getState().lang || 'fr';

    const _getContainer = () => document.getElementById('g9-dashboard-root');

    const _applyLanguageSystem = () => {
        const lang = _getLang();
        const isAR = lang === 'ar';

        document.querySelectorAll('#g9-dashboard-root [data-fr][data-ar]').forEach(el => {
            if (el.tagName !== 'INPUT' && el.tagName !== 'SELECT' && !el.hasAttribute('placeholder')) {
                el.textContent = isAR ? el.getAttribute('data-ar') : el.getAttribute('data-fr');
            }
        });

        document.querySelectorAll('#g9-dashboard-root [data-placeholder-fr][data-placeholder-ar]').forEach(el => {
            el.placeholder = isAR
                ? el.getAttribute('data-placeholder-ar')
                : el.getAttribute('data-placeholder-fr');
        });
    };

    FilterState.subscribe(() => {
        _applyLanguageSystem();
    });

    const setLanguage = (lang) => {
        FilterState.setState({ lang });
        if (!_currentCategoryId) {
            showHub();
        } else {
            _renderCategory(_currentCategoryId);
        }
    };

    const _showSpinner = () => {
        const c = _getContainer();
        if (c) c.innerHTML = `
            <div style="display:flex;justify-content:center;align-items:center;height:60vh;color:var(--primary);">
                <i class="fas fa-spinner fa-spin fa-3x"></i>
            </div>`;
    };

    const _injectDashboardStyles = () => {
        if (document.getElementById('g9-dashboard-styles')) return;
        const style = document.createElement('style');
        style.id = 'g9-dashboard-styles';
        style.textContent = `
            /* ── Filter action buttons ── */
            .g9-filter-actions {
                display: flex;
                gap: 12px;
                flex-shrink: 0;
            }
            .g9-btn {
                display: inline-flex;
                align-items: center;
                gap: 8px;
                font-family: inherit;
                font-size: 13px;
                font-weight: 700;
                cursor: pointer;
                border: none;
                border-radius: 50px;
                padding: 12px 24px;
                transition: all 0.3s;
            }
            .g9-btn-primary {
                background: var(--primary);
                color: white;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }
            .g9-btn-primary:hover {
                transform: translateY(-2px);
                box-shadow: 0 6px 12px rgba(28,75,45,0.2);
            }
            .g9-btn-outline {
                background: transparent;
                color: var(--primary);
                border: 2px solid var(--primary);
                padding: 10px 24px;
            }
            .g9-btn-outline:hover {
                background: rgba(28,75,45,0.05);
            }
            .g9-action-btn {
                display: inline-flex;
                align-items: center;
                gap: 6px;
                font-family: inherit;
                font-size: 12px;
                font-weight: 700;
                cursor: pointer;
                border-radius: 50px;
                padding: 8px 16px;
                transition: all 0.3s;
            }
            .g9-action-btn-outline {
                background: transparent;
                border: 2px solid var(--primary);
                color: var(--primary);
            }
            .g9-action-btn-outline:hover {
                background: rgba(28,75,45,0.08);
            }
            .g9-action-btn-solid {
                background: #1C4B2D;
                border: none;
                color: white;
            }
            .g9-action-btn-solid:hover {
                transform: translateY(-2px);
            }
            #g9-dashboard-root {
                overflow: visible !important;
            }
            .g9-filter-card {
                background: #fff;
                border-radius: 20px;
                padding: 20px 24px;
                margin-bottom: 24px;
                box-shadow: 0 4px 20px rgba(28,75,45,0.10);
                border: 1px solid rgba(28,75,45,0.12);
                position: relative;
                z-index: 1;
                pointer-events: auto;
            }
            .g9-page-header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                margin-bottom: 24px;
                flex-wrap: wrap;
                gap: 12px;
            }
            .g9-page-header .g9-page-title {
                display: flex;
                flex-direction: column;
                gap: 2px;
            }
            .g9-page-header .g9-page-title h2 {
                margin: 0;
                font-size: 22px;
                font-weight: 800;
                color: var(--primary-dark, #1C4B2D);
                line-height: 1.2;
            }
            .g9-page-header .g9-page-title p {
                margin: 0;
                font-size: 14px;
                color: var(--text-secondary, #666);
                line-height: 1.4;
            }
            .g9-page-header .g9-page-actions {
                display: flex;
                gap: 10px;
                align-items: center;
                flex-shrink: 0;
            }
            .g9-custom-select-wrapper {
                position: relative;
                width: 100%;
                user-select: none;
            }
            .g9-custom-select-wrapper select {
                display: none;
            }
            .g9-custom-select-trigger {
                display: flex;
                justify-content: space-between;
                align-items: center;
                border: 1px solid rgba(28,75,45,0.2);
                border-radius: 15px;
                padding: 10px 12px;
                font-size: 13px;
                background: rgba(255,255,255,0.9);
                color: var(--primary-dark, #1C4B2D);
                cursor: pointer;
                font-family: inherit;
                transition: border-color 0.2s, box-shadow 0.2s;
            }
            .g9-custom-select-trigger:hover,
            .g9-custom-select-wrapper.open .g9-custom-select-trigger {
                border-color: rgba(28,75,45,0.5);
                box-shadow: 0 0 0 3px rgba(28,75,45,0.08);
            }
            .g9-custom-select-trigger.disabled {
                opacity: 0.5;
                cursor: not-allowed;
                pointer-events: none;
                background: rgba(255,255,255,0.4);
            }
            .g9-custom-select-text {
                overflow: hidden;
                text-overflow: ellipsis;
                white-space: nowrap;
                margin-right: 8px;
            }
            html[dir="rtl"] .g9-custom-select-text {
                margin-right: 0;
                margin-left: 8px;
            }
            .g9-custom-select-icon {
                transition: transform 0.2s;
                font-size: 10px;
                color: var(--primary);
            }
            .g9-custom-select-wrapper.open .g9-custom-select-icon {
                transform: rotate(180deg);
            }
            .g9-custom-select-options {
                position: absolute;
                top: calc(100% + 4px);
                left: 0;
                right: 0;
                background: #fff;
                border: 1px solid rgba(28,75,45,0.12);
                border-radius: 12px;
                box-shadow: 0 8px 24px rgba(28,75,45,0.12);
                max-height: 220px;
                overflow-y: auto;
                z-index: 2000;
                display: none;
                flex-direction: column;
                padding: 8px 0;
            }
            .g9-custom-select-wrapper.open .g9-custom-select-options {
                display: flex;
                animation: g9FadeInDown 0.2s ease;
            }
            .g9-custom-select-option {
                padding: 8px 16px;
                font-size: 13px;
                color: var(--primary-dark, #1C4B2D);
                cursor: pointer;
                transition: background 0.2s;
            }
            .g9-custom-select-option:hover {
                background: rgba(28,75,45,0.05);
            }
            .g9-custom-select-option.selected {
                background: rgba(212,175,55,0.1);
                font-weight: 700;
            }
            .g9-custom-select-options::-webkit-scrollbar {
                width: 6px;
            }
            .g9-custom-select-options::-webkit-scrollbar-track {
                background: transparent;
            }
            .g9-custom-select-options::-webkit-scrollbar-thumb {
                background: rgba(28,75,45,0.2);
                border-radius: 3px;
            }
            .g9-custom-select-options::-webkit-scrollbar-thumb:hover {
                background: rgba(28,75,45,0.4);
            }
            @keyframes g9FadeInDown {
                from { opacity: 0; transform: translateY(-4px); }
                to { opacity: 1; transform: translateY(0); }
            }
            .g9-fade-in {
                animation: g9FadeIn 0.3s ease;
            }
            @keyframes g9FadeIn {
                from { opacity: 0; transform: translateY(8px); }
                to   { opacity: 1; transform: translateY(0); }
            }
            #g9-page-content > .stat-card,
            .g9-fade-in > .stat-card.g9-section-group {
                display: block !important;
                transform: none !important;
                transition: none !important;
                animation: none !important;
                background: #fff !important;
                border-color: rgba(28,75,45,0.12) !important;
                box-shadow: 0 4px 10px rgba(0,0,0,0.05) !important;
            }
            #g9-page-content > .stat-card:hover,
            #g9-page-content > .stat-card:focus,
            #g9-page-content > .stat-card:active,
            .g9-fade-in > .stat-card.g9-section-group:hover,
            .g9-fade-in > .stat-card.g9-section-group:focus,
            .g9-fade-in > .stat-card.g9-section-group:active {
                transform: none !important;
                background: #fff !important;
                border-color: rgba(28,75,45,0.12) !important;
                background-image: none !important;
                box-shadow: 0 4px 10px rgba(0,0,0,0.05) !important;
            }
            #g9-page-content > .stat-card::before,
            #g9-page-content > .stat-card::after,
            .g9-fade-in > .stat-card.g9-section-group::before,
            .g9-fade-in > .stat-card.g9-section-group::after {
                display: none !important;
            }
            .g9-dynamic-back-btn::after {
                font-family: 'Font Awesome 5 Free', 'FontAwesome';
                font-weight: 900;
                content: '\\f061';
            }
            html[dir="rtl"] .g9-dynamic-back-btn::after {
                content: '\\f060';
            }
            .g9-stats-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                gap: 20px;
            }
            .g9-kpi-card {
                background: #fff;
                border-radius: 16px;
                padding: 24px;
                box-shadow: 0 4px 15px rgba(28,75,45,0.05);
                display: flex;
                flex-direction: column;
                justify-content: center;
                border: 1px solid rgba(28,75,45,0.08);
                min-height: 130px;
            }
            .g9-kpi-card:hover {
                box-shadow: 0 8px 25px rgba(28,75,45,0.1);
                border-color: rgba(212,175,55,0.4);
            }
            .g9-kpi-header {
                display: flex;
                justify-content: space-between;
                align-items: flex-start;
                margin-bottom: 12px;
                gap: 12px;
            }
            .g9-kpi-icon {
                width: 48px;
                height: 48px;
                border-radius: 12px;
                background: rgba(212,175,55,0.15);
                color: var(--primary);
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 20px;
                flex-shrink: 0;
            }
            html[dir="rtl"] .g9-kpi-header {
                flex-direction: row-reverse;
            }
            html[dir="rtl"] .g9-kpi-icon {
                margin-left: 0;
                margin-right: 0;
            }
            .g9-kpi-value {
                font-size: 28px;
                font-weight: 900;
                color: var(--primary-dark);
                line-height: 1.2;
                font-family: 'DM Sans', sans-serif;
            }
            html[dir="rtl"] .g9-kpi-value {
                text-align: right;
            }
            .g9-kpi-label {
                font-size: 13px;
                color: var(--text-secondary, #666);
                font-weight: 700;
                line-height: 1.3;
            }
            html[dir="rtl"] .g9-kpi-label {
                text-align: right;
            }
            html[dir="rtl"] .g9-action-btn {
                flex-direction: row-reverse;
            }
            html[dir="rtl"] .g9-filter-actions {
                flex-direction: row-reverse;
            }
            .g9-kpi-card .stat-label {
                font-size: 13px;
                font-weight: 700;
                line-height: 1.3;
            }
            .g9-cat-card {
                background: #fff;
                border: 1px solid rgba(28,75,45,0.08);
                border-radius: 16px;
                padding: 24px 16px;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                gap: 16px;
                cursor: pointer;
                transition: all 0.3s ease;
                box-shadow: 0 4px 15px rgba(28,75,45,0.04);
            }
            .g9-cat-card:hover {
                transform: translateY(-4px);
                box-shadow: 0 8px 25px rgba(28,75,45,0.1);
                border-color: rgba(212,175,55,0.4);
            }
            .g9-cat-icon {
                width: 60px;
                height: 60px;
                border-radius: 50%;
                background: rgba(28,75,45,0.05);
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 26px;
                color: var(--primary);
                transition: all 0.3s ease;
            }
            .g9-cat-card:hover .g9-cat-icon {
                background: var(--primary);
                color: #fff;
                transform: scale(1.1);
            }
            .g9-cat-label {
                font-size: 15px;
                font-weight: 800;
                color: var(--primary-dark);
                text-align: center;
            }

            /* ── Category mode: compact header + hidden sidebar ── */
            body.g9-category-mode #sidebar {
                display: none !important;
            }
            body.g9-category-mode .main-container {
                grid-template-columns: 1fr !important;
            }
            body.g9-category-mode header {
                padding: 0.6rem 2rem;
                top: 12px;
                backdrop-filter: blur(20px);
                -webkit-backdrop-filter: blur(20px);
                box-shadow: 0 4px 20px rgba(0,0,0,0.08);
            }
            body.g9-category-mode #content {
                padding-top: 10px;
            }

            /* ── Chart cards: remove hover lift, keep clean ── */
            .chart-card {
                box-shadow: 0 2px 12px rgba(28,75,45,0.08) !important;
                transition: box-shadow 0.2s ease !important;
            }
            .chart-card:hover {
                box-shadow: 0 6px 20px rgba(28,75,45,0.12) !important;
            }

            /* ── Chart card: stable dimensions (dashboard only) ── */
            #g9-page-content .charts-grid .chart-card {
                min-height: 390px;
                display: flex;
                flex-direction: column;
            }
            #g9-page-content .chart-card .chart-header {
                flex-shrink: 0;
            }
            #g9-page-content .chart-card .chart-header h3 {
                margin: 0;
                line-height: 1.4;
            }
            #g9-page-content .chart-card .chart-container {
                flex: 1;
                min-height: 250px;
                width: 100%;
            }
        `;
        document.head.appendChild(style);
    };

    const _buildFilterBar = () => {
        const lang = _getLang();
        const state = FilterState.getState();
        const hasWilaya = !!state.wilaya_id;

        const campagneOptions = _metadata.campagnes.map(c =>
            `<option value="${c.id}" ${state.campagne_id == c.id ? 'selected' : ''}>
                ${lang === 'ar' ? c.name_ar : c.name_fr}
             </option>`
        ).join('');

        const wilayaOptions = _metadata.wilayas.map(w =>
            `<option value="${w.id}" ${state.wilaya_id == w.id ? 'selected' : ''}>
                ${lang === 'ar' ? w.name_ar : w.name_fr}
             </option>`
        ).join('');

        const communeOptions = hasWilaya
            ? _metadata.communes
                .filter(c => c.wilaya_id == state.wilaya_id)
                .map(c =>
                    `<option value="${c.id}" ${state.commune_id == c.id ? 'selected' : ''}>
                        ${lang === 'ar' ? c.name_ar : c.name_fr}
                     </option>`
                ).join('')
            : '';

        return `
        <div class="g9-filter-card">
            <div style="border-bottom:2px solid rgba(212,175,55,0.3); padding-bottom:12px; margin-bottom:20px;">
                <h3 style="color:var(--primary-dark); font-size:14px; font-weight:700; text-transform:uppercase; letter-spacing:0.5px; margin:0;"
                    data-fr="FILTRES DE SÉLECTION" data-ar="فلاتر الاختيار">${lang === 'ar' ? 'فلاتر الاختيار' : 'FILTRES DE SÉLECTION'}</h3>
            </div>

            <div style="display:flex; flex-wrap:wrap; gap:16px; align-items:flex-end;">
                <div style="display:flex;flex-direction:column;gap:6px;min-width:180px;">
                    <label style="font-size:11px;font-weight:700;color:var(--primary);text-transform:uppercase;letter-spacing:0.5px;">
                        ${lang === 'ar' ? 'الحملة الفلاحية' : 'Campagne agricole'}
                    </label>
                    <select id="g9-filter-campagne" class="g9-filter-select">
                        ${campagneOptions}
                    </select>
                </div>

                <div style="display:flex;flex-direction:column;gap:6px;min-width:180px;">
                    <label style="font-size:11px;font-weight:700;color:var(--primary);text-transform:uppercase;letter-spacing:0.5px;">
                        ${lang === 'ar' ? 'الولاية' : 'Wilaya'}
                    </label>
                    <select id="g9-filter-wilaya" class="g9-filter-select">
                        <option value="">${lang === 'ar' ? 'كل الولايات' : 'Toutes les wilayas'}</option>
                        ${wilayaOptions}
                    </select>
                </div>

                <div style="display:flex;flex-direction:column;gap:6px;min-width:180px;">
                    <label id="g9-commune-label" style="font-size:11px;font-weight:700;color:var(--primary);text-transform:uppercase;letter-spacing:0.5px;opacity:${hasWilaya ? '1' : '0.4'};transition:opacity 0.3s;">
                        ${lang === 'ar' ? 'البلدية' : 'Commune'}
                    </label>
                    <select id="g9-filter-commune" class="g9-filter-select" ${hasWilaya ? '' : 'disabled'}
                        title="${lang === 'ar' ? 'اختر الولاية أولاً' : 'Sélectionnez une wilaya d\'abord'}">
                        <option value="">${lang === 'ar' ? (hasWilaya ? 'كل البلديات' : 'اختر الولاية أولاً') : (hasWilaya ? 'Toutes les communes' : 'Choisir une wilaya d\'abord')}</option>
                        ${communeOptions}
                    </select>
                </div>

                <div style="flex-grow:1;"></div>

                <div class="g9-filter-actions">
                    <button onclick="App.applyFilters()" class="g9-btn g9-btn-primary">
                        <i class="fas fa-check"></i>
                        <span>${lang === 'ar' ? 'تطبيق' : 'Appliquer'}</span>
                    </button>

                    <button onclick="App.resetFilters()" class="g9-btn g9-btn-outline">
                        <i class="fas fa-rotate-right"></i>
                        <span>${lang === 'ar' ? 'إعادة تعيين' : 'Réinitialiser'}</span>
                    </button>
                </div>
            </div>
        </div>`;
    };

    const _bindFilterEvents = () => {
        const wilaya = document.getElementById('g9-filter-wilaya');
        const commune = document.getElementById('g9-filter-commune');
        const communeLabel = document.getElementById('g9-commune-label');

        if (wilaya) {
            wilaya.addEventListener('change', (e) => {
                const wId = e.target.value;
                const lang = _getLang();
                if (commune) {
                    if (wId) {
                        commune.disabled = false;
                        commune.style.opacity = '1';
                        commune.style.cursor = 'pointer';
                        if (communeLabel) communeLabel.style.opacity = '1';
                        commune.innerHTML =
                            `<option value="">${lang === 'ar' ? 'كل البلديات' : 'Toutes les communes'}</option>` +
                            _metadata.communes
                                .filter(c => c.wilaya_id == wId)
                                .map(c => `<option value="${c.id}">${lang === 'ar' ? c.name_ar : c.name_fr}</option>`)
                                .join('');
                    } else {
                        commune.disabled = true;
                        commune.style.opacity = '0.5';
                        commune.style.cursor = 'not-allowed';
                        if (communeLabel) communeLabel.style.opacity = '0.4';
                        commune.innerHTML = `<option value="">${lang === 'ar' ? 'اختر الولاية أولاً' : 'Choisir une wilaya d\'abord'}</option>`;
                        FilterState.setState({ commune_id: null });
                    }
                }
            });
        }
    };

    const showHub = async () => {
        const lang = _getLang();
        const container = _getContainer();
        if (!container) return;

        ChartFactory.destroyAll();
        _currentCategoryId = null;

        // Restore normal header + sidebar in hub mode
        document.body.classList.remove('g9-category-mode');

        _showSpinner();

        if (_metadata.campagnes.length === 0) await _loadMetadata();

        const state = FilterState.getState();
        const kpis = await ApiService.fetchData('/overview/kpis', state) || { items: [] };

        container.innerHTML = `
        <div class="g9-fade-in" style="padding:20px;">

            <div class="g9-page-header">
                <div class="g9-page-title">
                    <h2 data-ar="لوحة القيادة" data-fr="Tableau de bord">${lang === 'ar' ? 'لوحة القيادة' : 'Tableau de bord'}</h2>
                    <p data-ar="المنصة الوطنية لصنع القرار الزراعي" data-fr="Plateforme nationale d'aide à la décision agricole">${lang === 'ar' ? 'المنصة الوطنية لصنع القرار الزراعي' : 'Plateforme nationale d\'aide à la décision agricole'}</p>
                </div>
            </div>

            <div class="stat-card g9-section-group" style="padding:20px 24px; margin-bottom:24px; box-shadow:0 4px 20px rgba(28,75,45,0.08);">
                <div style="border-bottom:2px solid rgba(212,175,55,0.3); padding-bottom:12px; margin-bottom:16px;">
                    <h3 style="color:var(--primary-dark); font-size:14px; font-weight:700; text-transform:uppercase; letter-spacing:0.5px;"
                        data-fr="CHIFFRES CLÉS NATIONAUX" data-ar="الأرقام الوطنية الرئيسية">${lang === 'ar' ? 'الأرقام الوطنية الرئيسية' : 'CHIFFRES CLÉS NATIONAUX'}</h3>
                </div>
                <div class="g9-stats-grid">
                    ${_renderHubKpis(kpis.items || [], lang)}
                </div>
            </div>

            <div class="stat-card g9-section-group" style="padding:20px 24px; margin-bottom:24px; box-shadow:0 4px 20px rgba(28,75,45,0.08);">
                <div style="border-bottom:2px solid rgba(212,175,55,0.3); padding-bottom:12px; margin-bottom:16px;">
                    <h3 style="color:var(--primary-dark); font-size:14px; font-weight:700; text-transform:uppercase; letter-spacing:0.5px;"
                        data-fr="EXPLORATION PAR CATÉGORIE" data-ar="استكشاف حسب الفئة">${lang === 'ar' ? 'استكشاف حسب الفئة' : 'EXPLORATION PAR CATÉGORIE'}</h3>
                </div>
                <div class="g9-stats-grid">
                    ${CATEGORIES.map(cat => _renderHubCard(cat, lang)).join('')}
                </div>
            </div>

        </div>`;

        _applyLanguageSystem();
    };

    const _renderHubCard = (cat, lang) => `
        <div class="g9-cat-card" onclick="App.openCategory('${cat.id}')">
            <div class="g9-cat-icon">
                <i class="fas ${cat.icon}"></i>
            </div>
            <div class="g9-cat-label" data-ar="${cat.label_ar}" data-fr="${cat.label_fr}">
                ${lang === 'ar' ? cat.label_ar : cat.label_fr}
            </div>
        </div>`;

    const _renderHubKpis = (items, lang) => {
        if (!items || items.length === 0) {
            return Array(4).fill(0).map(() =>
                `<div class="g9-kpi-card">
                    <div class="g9-kpi-header">
                        <div class="g9-kpi-value">—</div>
                        <div class="g9-kpi-icon"><i class="fas fa-chart-line"></i></div>
                    </div>
                    <div class="g9-kpi-label">—</div>
                </div>`
            ).join('');
        }
        return items.map(item => {
            const value = lang === 'ar' ? item.value_ar : item.value_fr;
            const label = lang === 'ar' ? (item.label_ar || item.key) : (item.label_fr || item.key);
            let icon = 'fa-chart-line';

            if (item.key.includes('exploitation')) icon = 'fa-home';
            if (item.key.includes('exploitant')) icon = 'fa-users';
            if (item.key.includes('sau')) icon = 'fa-leaf';
            if (item.key.includes('irrigu')) icon = 'fa-tint';
            if (item.key.includes('bovins') || item.key.includes('cheptel')) icon = 'fa-paw';
            if (item.key.includes('tractor')) icon = 'fa-tractor';
            if (item.key.includes('valide')) icon = 'fa-clipboard-list';
            if (item.key.includes('femme')) icon = 'fa-seedling';

            return `
            <div class="g9-kpi-card">
                <div class="g9-kpi-header">
                    <div class="g9-kpi-value">${value ?? '—'}</div>
                    <div class="g9-kpi-icon"><i class="fas ${icon}"></i></div>
                </div>
                <div class="g9-kpi-label" data-fr="${item.label_fr || item.key}" data-ar="${item.label_ar || item.key}">${label}</div>
            </div>`;
        }).join('');
    };

    const openCategory = (categoryId) => {
        _renderCategory(categoryId);
    };

    const _renderCategory = async (categoryId) => {
        const cat = CATEGORIES.find(c => c.id === categoryId);
        if (!cat) { showHub(); return; }

        const lang = _getLang();
        const container = _getContainer();
        if (!container) return;

        ChartFactory.destroyAll();

        _currentCategoryId = categoryId;

        // Compact header + hide sidebar in category mode
        document.body.classList.add('g9-category-mode');

        _showSpinner();

        if (_metadata.campagnes.length === 0) await _loadMetadata();

        FilterState.setState({
            campagne_id: _metadata.campagnes.length > 0 ? _metadata.campagnes[0].id : null,
            wilaya_id: null,
            commune_id: null
        });

        const module = cat.module();

        container.innerHTML = `
        <div class="g9-fade-in" style="padding:20px;">

            <div class="g9-page-header">
                <div class="g9-page-title">
                    <h2 data-ar="${cat.label_ar}" data-fr="${cat.label_fr}">${lang === 'ar' ? cat.label_ar : cat.label_fr}</h2>
                    <p data-ar="تحليل مفصل" data-fr="Analyse détaillée">${lang === 'ar' ? 'تحليل مفصل' : 'Analyse détaillée'}</p>
                </div>
                <div class="g9-page-actions">
                    <button onclick="App.exportCSV()" class="g9-action-btn g9-action-btn-solid">
                        <span data-fr="Exporter CSV" data-ar="تصدير CSV">${lang === 'ar' ? 'تصدير CSV' : 'Exporter CSV'}</span>
                        <i class="fas fa-database"></i>
                    </button>

                    <button class="g9-action-btn g9-action-btn-outline g9-dynamic-back-btn" onclick="App.goBack()">
                        <span data-ar="العودة" data-fr="Retour">${lang === 'ar' ? 'العودة' : 'Retour'}</span>
                    </button>
                </div>
            </div>

            ${_buildFilterBar()}

            <div id="g9-page-content"></div>

        </div>`;

        _bindFilterEvents();
        _applyLanguageSystem();

        try {
            if (module && typeof module.init === 'function') {
                module.init();
            }
        } catch (e) {
            console.error(`Error initializing ${categoryId}:`, e);
        }
    };

    const goBack = () => {
        showHub();
    };

    const _loadMetadata = async () => {
        try {
            const data = await ApiService.fetchData('/metadata/filters');
            if (data) {
                _metadata.campagnes = data.campagnes || [];
                _metadata.wilayas = data.wilayas || [];
                _metadata.communes = data.communes || [];
                if (_metadata.campagnes.length > 0 && !FilterState.getState().campagne_id) {
                    FilterState.setState({ campagne_id: _metadata.campagnes[0].id });
                }
            }
        } catch (e) {
            console.warn('Could not load metadata:', e);
        }
    };

    const applyFilters = () => {
        const campagne = document.getElementById('g9-filter-campagne');
        const wilaya = document.getElementById('g9-filter-wilaya');
        const commune = document.getElementById('g9-filter-commune');

        let update = {
            campagne_id: campagne?.value || null,
            wilaya_id: wilaya?.value || null,
            commune_id: commune?.value || null
        };

        if (_currentCategoryId) {
            const cat = CATEGORIES.find(c => c.id === _currentCategoryId);
            const module = cat?.module();
            if (module && typeof module.getFilterValues === 'function') {
                const extras = module.getFilterValues();
                update = { ...update, ...extras };
            }
        }

        FilterState.setState(update);
    };

    const resetFilters = () => {
        const { lang, campagne_id } = FilterState.getState();
        FilterState.setState({ wilaya_id: null, commune_id: null });
        if (_currentCategoryId) { ChartFactory.destroyAll(); _renderCategory(_currentCategoryId); }
        else { showHub(); }
    };

    const exportCSV = () => {
        const lang = _getLang();
        const rows = [lang === 'ar' ? ['التسمية', 'القيمة'] : ['Label', 'Valeur']];
        ChartFactory.getAll().forEach((chart, canvasId) => {
            if (!chart || !chart.data) return;
            const labels = chart.data.labels || [];
            const data = chart.data.datasets[0]?.data || [];
            labels.forEach((label, i) => rows.push([label, data[i] ?? '']));
            rows.push(['', '']);
        });
        const csv = '\uFEFF' + rows.map(r => r.join(',')).join('\n');
        const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${_currentCategoryId || 'dashboard'}_${new Date().toISOString().slice(0, 10)}.csv`;
        a.click();
        URL.revokeObjectURL(url);
    };

    const _initCustomSelect = (select) => {
        if (select._g9CustomSelectInitialized) return;
        select._g9CustomSelectInitialized = true;

        const wrapper = document.createElement('div');
        wrapper.className = 'g9-custom-select-wrapper';
        select.parentNode.insertBefore(wrapper, select);
        wrapper.appendChild(select);

        const trigger = document.createElement('div');
        trigger.className = 'g9-custom-select-trigger';

        const triggerText = document.createElement('span');
        triggerText.className = 'g9-custom-select-text';

        const triggerIcon = document.createElement('i');
        triggerIcon.className = 'g9-custom-select-icon fas fa-chevron-down';

        trigger.appendChild(triggerText);
        trigger.appendChild(triggerIcon);
        wrapper.appendChild(trigger);

        const optionsContainer = document.createElement('div');
        optionsContainer.className = 'g9-custom-select-options';
        wrapper.appendChild(optionsContainer);

        const sync = () => {
            if (select.disabled) {
                trigger.classList.add('disabled');
            } else {
                trigger.classList.remove('disabled');
            }

            optionsContainer.innerHTML = '';
            let selectedText = '';

            Array.from(select.options).forEach(option => {
                const optDiv = document.createElement('div');
                optDiv.className = `g9-custom-select-option ${option.selected ? 'selected' : ''}`;
                optDiv.textContent = option.textContent;

                if (option.selected) selectedText = option.textContent;

                optDiv.addEventListener('click', (e) => {
                    e.stopPropagation();
                    select.value = option.value;
                    wrapper.classList.remove('open');
                    select.dispatchEvent(new Event('change', { bubbles: true }));
                    sync();
                });
                optionsContainer.appendChild(optDiv);
            });
            triggerText.textContent = selectedText || '...';
        };

        trigger.addEventListener('click', (e) => {
            e.stopPropagation();
            if (select.disabled) return;

            document.querySelectorAll('.g9-custom-select-wrapper.open').forEach(el => {
                if (el !== wrapper) el.classList.remove('open');
            });

            wrapper.classList.toggle('open');
        });

        sync();

        const observer = new MutationObserver(sync);
        observer.observe(select, { childList: true, attributes: true, attributeFilter: ['disabled', 'value'] });

        select.addEventListener('change', sync);
    };

    const _watchForSelects = () => {
        const root = _getContainer();
        if (!root) return;

        root.querySelectorAll('select.g9-filter-select').forEach(_initCustomSelect);

        if (_dashboardObserver) _dashboardObserver.disconnect();

        _dashboardObserver = new MutationObserver((mutations) => {
            mutations.forEach(mutation => {
                mutation.addedNodes.forEach(node => {
                    if (node.nodeType === 1) {
                        if (node.matches && node.matches('select.g9-filter-select')) {
                            _initCustomSelect(node);
                        }
                        if (node.querySelectorAll) {
                            node.querySelectorAll('select.g9-filter-select').forEach(_initCustomSelect);
                        }
                    }
                });
            });
        });

        _dashboardObserver.observe(root, { childList: true, subtree: true });

        document.addEventListener('click', () => {
            document.querySelectorAll('.g9-custom-select-wrapper.open').forEach(el => {
                el.classList.remove('open');
            });
        });
    };

    const init = () => {
        _injectDashboardStyles();
        _watchForSelects();

        const globalLang = (typeof I18n !== 'undefined' && typeof I18n.getLanguage === 'function')
            ? I18n.getLanguage() : 'fr';
        FilterState.setState({ lang: globalLang });

        document.addEventListener('app:language-changed', (e) => {
            const newLang = e.detail?.lang || 'fr';
            if (FilterState.getState().lang !== newLang) {
                setLanguage(newLang);
            }
        });

        showHub();
    };

    const cleanup = () => {
        ChartFactory.destroyAll();
        document.body.classList.remove('g9-category-mode');
        if (_dashboardObserver) {
            _dashboardObserver.disconnect();
            _dashboardObserver = null;
        }
        _currentCategoryId = null;
    };

    return {
        init,
        cleanup,
        showHub,
        openCategory,
        goBack,
        applyFilters,
        resetFilters,
        setLanguage,
        exportCSV,
        getMetadata: () => _metadata
    };
})();
