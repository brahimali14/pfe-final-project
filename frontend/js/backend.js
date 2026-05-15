// ===============================
// GLOBAL VARIABLES
// ===============================

// ===============================
// GLOBAL STATE
// ===============================
let currentLang = (window.I18n && typeof window.I18n.getLanguage === 'function')
    ? window.I18n.getLanguage()
    : (localStorage.getItem('lang') || 'ar');
let currentUser  = null;
let _authReady   = false;   // set to true once initAuth() resolves — guards premature routing
const pageCache       = {};
const componentsCache = {};
const NO_CACHE_PAGES = new Set(['sig-map', 'dashboard']);

// ===============================
// ROLE CONSTANTS — single source of truth for role names in the frontend.
// These must match the backend RoleEnum values exactly.
// ===============================
const ROLES = Object.freeze({
    ADMIN:      'admin',
    SUPERVISOR: 'supervisor',
    CONTROLEUR: 'controleur',
    AGENT:      'agent',
});

// Shorthand sets used by PAGE_PERMISSIONS below.
const _PRIVILEGED = [ROLES.ADMIN, ROLES.SUPERVISOR, ROLES.CONTROLEUR];
const _MONITORING  = [ROLES.ADMIN, ROLES.SUPERVISOR];

// Page registry — order = sidebar order
// `roles`: if set, the menu item is only shown to users with at least one matching role.
// Pages without a `roles` field are visible to every authenticated user.
const PAGES = [
    { id: "dashboard",          ar: "الرئيسية",         fr: "Tableau de bord",  icon: "fas fa-gauge"          },
    { id: "campaigns-manager",  ar: "حملات الإحصاء",    fr: "Campagnes",        icon: "fas fa-calendar-alt"   },
    { id: "exploitants",        ar: "المستغلون",         fr: "Exploitants",      icon: "fas fa-users"          },
    { id: "exploitations",      ar: "المستغلات",         fr: "Exploitations",    icon: "fas fa-tractor"        },
    { id: "sig-map",            ar: "خريطة SIG",         fr: "Carte SIG",        icon: "fas fa-map-marked-alt" },
    { id: "monitoring",         ar: "المراقبة",           fr: "Monitoring",       icon: "fas fa-chart-line",    roles: _PRIVILEGED },
    { id: "references",         ar: "الإدارة",            fr: "Administration",   icon: "fas fa-list-alt",      roles: [ROLES.ADMIN, ROLES.SUPERVISOR] },
    { id: "users",              ar: "المستخدمون",        fr: "Utilisateurs",     icon: "fas fa-user-cog",      roles: [ROLES.ADMIN] },
    { id: "admin-db",           ar: "قاعدة البيانات",    fr: "Base de données",  icon: "fas fa-database",      roles: [ROLES.ADMIN] },
];

// Whitelisted routes for hash navigation (#page or #page?query)
const ROUTES = {
    dashboard: "dashboard.html",
    profile: "profile.html",
    exploitants: "exploitants.html",
    exploitations: "exploitations.html",
    "campaigns-manager": "campaigns-manager.html",
    recensements: "recensements.html",
    references: "references.html",
    users: "users.html",
    "admin-db": "admin-db.html",
    "sig-map": "sig-map.html",
    "monitoring": "monitoring.html",
    "audit-logs": "audit-logs.html",
    "anomaly-detection": "anomaly-detection.html",
    "login-monitoring": "login-monitoring.html",
    "reference-crud": "reference-crud.html",
    "census-wizard": "census-wizard.html",
    "recensement-report": "recensement-report.html",
};

// ===============================
// ROUTE-LEVEL RBAC
// ===============================
// Maps route id → roles that may access it.
// Routes NOT listed here are accessible to every authenticated user.
const PAGE_PERMISSIONS = {
    'users':              [ROLES.ADMIN],
    'admin-db':           [ROLES.ADMIN],
    'references':         [ROLES.ADMIN, ROLES.SUPERVISOR],
    'monitoring':         _PRIVILEGED,
    'audit-logs':         _PRIVILEGED,
    'anomaly-detection':  _PRIVILEGED,
    'login-monitoring':   _MONITORING,
};

/**
 * Returns true when the currently logged-in user may navigate to `page`.
 * Blocks navigation until auth is ready to prevent the race window between
 * DOMContentLoaded and the async initAuth() resolution.
 */
function hasPermission(page) {
    if (!_authReady) return false;                // block until auth resolved
    var allowed = PAGE_PERMISSIONS[page];
    if (!allowed) return true;                    // no restriction on this page
    if (!currentUser) return false;               // auth guard will redirect
    var userRoles = currentUser.roles || [];
    return allowed.some(function (r) { return userRoles.includes(r); });
}

let currentRouteRequest = 0;

// ===============================
// AUTH GUARD
// ===============================
async function initAuth() {
    try {
        currentUser = await Api.getMe(true, { silent: true });
        window.currentUser = currentUser;
        _authReady = true;
        document.dispatchEvent(new Event('authReady'));
        return true;
    } catch {
        window.location.href = "login.html";
        return false;
    }
}

// ===============================
// COMPONENT LOADER
// ===============================
async function loadComponent(id, file) {
    try {
        if (componentsCache[file]) {
            document.getElementById(id).innerHTML = componentsCache[file];
            if (window.I18n && typeof window.I18n.applyTranslations === 'function') {
                window.I18n.applyTranslations(document.getElementById(id));
            }
            return;
        }
        const res = await fetch(file);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const html = await res.text();
        componentsCache[file] = html;
        document.getElementById(id).innerHTML = html;
        if (window.I18n && typeof window.I18n.applyTranslations === 'function') {
            window.I18n.applyTranslations(document.getElementById(id));
        }
    } catch (err) {
        console.error(`loadComponent error (${file}):`, err);
    }
}

// ===============================
// SCRIPT RE-EXECUTOR
// Re-runs <script> tags injected via innerHTML
// ===============================
async function runScripts(container) {
    const scripts = Array.from(container.querySelectorAll('script'));
    for (const old of scripts) {
        const s = document.createElement('script');
        [...old.attributes].forEach(a => s.setAttribute(a.name, a.value));
        s.textContent = old.textContent;

        if (s.src) {
            await new Promise((resolve) => {
                s.onload = resolve;
                s.onerror = () => {
                    console.error('[router] script load failed', s.src);
                    resolve();
                };
                old.parentNode.replaceChild(s, old);
            });
        } else {
            old.parentNode.replaceChild(s, old);
        }
    }
}

function runPageUnmount() {
    if (typeof window.PageUnmount === 'function') {
        try {
            window.PageUnmount();
        } catch (err) {
            console.error('[router] PageUnmount error', err);
        }
    }
    // Reset hooks so previous page callbacks are not reused accidentally.
    window.PageMount = undefined;
    window.PageUnmount = undefined;
}

function runPageMount() {
    if (typeof window.PageMount === 'function') {
        try {
            window.PageMount();
        } catch (err) {
            console.error('[router] PageMount error', err);
        }
    }
}

function reportRouterError(route, hash, err) {
    console.error('[router] navigation failure', {
        route,
        hash,
        error: err,
        message: err && err.message,
        stack: err && err.stack,
    });
    if (window.UI && typeof window.UI.showError === 'function') {
        window.UI.showError(window.t ? window.t('navigation_error') : 'navigation_error');
    }
}

// ===============================
// ROUTER (hash-based)
// ===============================
async function router() {
    // Block routing until auth is resolved — prevents race on hard-page-refresh
    // and direct-URL access before initAuth() completes.
    if (!_authReady) return;

    const rawHash = window.location.hash.replace('#', '') || 'dashboard';
    const requestedPage = (rawHash.split('?')[0] || 'dashboard').trim();
    const hash = window.location.hash || '#dashboard';

    // Reject unknown hashes and normalize to dashboard.
    if (!ROUTES[requestedPage]) {
        if (requestedPage !== 'dashboard') {
            window.location.hash = 'dashboard';
            return;
        }
    }

    const page = ROUTES[requestedPage] ? requestedPage : 'dashboard';

    // RBAC gate: redirect unauthorized direct-URL navigation to dashboard
    if (!hasPermission(page)) {
        window.location.hash = 'dashboard';
        return;
    }

    if (NO_CACHE_PAGES.has(page)) {
        delete pageCache[page];
    }
    const requestId = ++currentRouteRequest;
    const content = document.getElementById('content');
    if (!content) return;

    // Allow pages to cleanup listeners/timers before replacement.
    runPageUnmount();

    // Loading indicator
    content.innerHTML = `<div class="app-state app-state-loading">
        <i class="fas fa-spinner fa-spin app-state-icon"></i>
    </div>`;

    try {
        // Fast path: cached HTML avoids network and makes navigation instant.
        if (pageCache[page]) {
            if (requestId !== currentRouteRequest) return;
            content.innerHTML = pageCache[page];
            if (window.I18n && typeof window.I18n.applyTranslations === 'function') {
                window.I18n.applyTranslations(content);
            }
            await runScripts(content);
            runPageMount();
            if (requestId !== currentRouteRequest) return;
            window.scrollTo(0, 0);
            updateActiveMenu(page === 'reference-crud' ? 'references' : page);
            return;
        }

        const fileName = ROUTES[page];
        const res = await fetch(`pages/${fileName}`);
        if (!res.ok) throw new Error('404');
        const html = await res.text();
        pageCache[page] = html;

        // Ignore stale responses from previous route requests.
        if (requestId !== currentRouteRequest) return;

        content.innerHTML = html;
        if (window.I18n && typeof window.I18n.applyTranslations === 'function') {
            window.I18n.applyTranslations(content);
        }
        await runScripts(content);
        runPageMount();

        if (requestId !== currentRouteRequest) return;

        window.scrollTo(0, 0);
        updateActiveMenu(page === 'reference-crud' ? 'references' : page);
    } catch (err) {
        if (requestId !== currentRouteRequest) return;
        reportRouterError(page, hash, err);
        var notFoundText = window.t ? window.t('page_not_found') : 'page_not_found';
        content.innerHTML = `
        <div class="app-state app-state-error app-state-spacious">
            <i class="fas fa-exclamation-triangle app-state-icon"></i>
            <h3>${notFoundText}</h3>
        </div>`;
    }
}

function navigate(page) { window.location.hash = page; }
window.addEventListener('hashchange', router);

function getHashRouteInfo() {
    const rawHash = window.location.hash.replace('#', '') || 'dashboard';
    const parts = rawHash.split('?');
    const page = (parts[0] || 'dashboard').trim();
    const queryString = parts.slice(1).join('?');
    const params = new URLSearchParams(queryString);
    return { page, params, rawHash, queryString };
}

window.RouterUtils = {
    navigate,
    getHashRouteInfo,
};

// ===============================
// MENU ACTIVE STATE
// ===============================
function updateActiveMenu(page) {
    document.querySelectorAll('.menu-item').forEach(i => i.classList.remove('active'));
    const active = document.querySelector(`[data-page="${page}"]`);
    if (active) active.classList.add('active');
}

// ===============================
// SIDEBAR GENERATOR
// ===============================
function generateMenu() {
    const menu = document.getElementById('menu');
    if (!menu) return;
    menu.innerHTML = '';
    const userRoles = currentUser?.roles || [];
    // A-6: Filter pages using the roles field — items are only shown when the user
    // holds at least one of the required roles. Items without `roles` are visible to all.
    PAGES.filter(p => {
        if (p.roles && p.roles.length > 0) {
            return p.roles.some(r => userRoles.includes(r));
        }
        // Legacy adminOnly support (kept for backward compat)
        if (p.adminOnly) return userRoles.includes(ROLES.ADMIN);
        return true;
    }).forEach(p => {
        const item = document.createElement('div');
        item.className = 'menu-item';
        item.dataset.page = p.id;
        item.onclick = p.url ? () => { window.location.href = p.url; } : () => navigate(p.id);
        item.innerHTML = `
            <i class="${p.icon}"></i>
            <span class="lang-ar">${p.ar}</span>
            <span class="lang-fr is-hidden">${p.fr}</span>`;
        menu.appendChild(item);
    });
}

// ===============================
// HEADER USER INFO
// ===============================
function populateHeader(user) {
    const nameEl = document.getElementById('userName');
    const roleEl = document.getElementById('displayRole');
    if (!user) return;
    if (nameEl) {
        const lang = (window.I18n && typeof window.I18n.getLanguage === 'function')
            ? window.I18n.getLanguage()
            : currentLang;
        const fullName = lang === 'ar'
            ? `${user.prenom_ar || user.prenom_fr || ''} ${user.nom_ar || user.nom_fr || ''}`.trim()
            : `${user.prenom_fr || user.prenom_ar || ''} ${user.nom_fr || user.nom_ar || ''}`.trim();
        nameEl.textContent = fullName;
    }
    if (roleEl) {
        const map = {
            admin:      window.t ? window.t('role_admin')      : 'role_admin',
            supervisor: window.t ? window.t('role_supervisor') : 'role_supervisor',
            controleur: window.t ? window.t('role_controleur') : 'role_controleur',
            agent:      window.t ? window.t('role_agent')      : 'role_agent',
        };
        roleEl.textContent = map[user.roles?.[0]] ?? (window.t ? window.t('role_agent') : 'role_agent');
    }
}

function syncShellAccessibility() {
    var lang = (window.I18n && typeof window.I18n.getLanguage === 'function')
        ? window.I18n.getLanguage()
        : currentLang;
    var profileBtn = document.getElementById('profile-btn');
    var langBtn = document.getElementById('master-lang-toggle');
    var logoutBtn = document.getElementById('logout-btn');
    var appLogo = document.querySelector('.app-logo');
    var splashLoader = document.querySelector('.splash-loader[role="progressbar"]');

    if (appLogo) {
        appLogo.setAttribute('aria-label', lang === 'ar' ? 'الذهاب إلى لوحة التحكم' : 'Aller au tableau de bord');
    }
    if (profileBtn) {
        profileBtn.setAttribute('aria-label', lang === 'ar' ? 'فتح الملف الشخصي' : 'Ouvrir le profil utilisateur');
    }
    if (langBtn) {
        langBtn.setAttribute('aria-label', lang === 'ar' ? 'التبديل إلى الفرنسية' : 'Basculer vers l\'arabe');
    }
    if (logoutBtn) {
        logoutBtn.setAttribute('aria-label', lang === 'ar' ? 'تسجيل الخروج' : 'Se deconnecter');
    }
    if (splashLoader) {
        splashLoader.setAttribute('aria-valuenow', String(Math.min(100, Math.max(0, parseInt((document.getElementById('splashProgress') || {}).style.width, 10) || 0))));
    }
}

// ===============================
// LANGUAGE TOGGLE
// ===============================
function toggleLanguage() {
    currentLang = currentLang === 'ar' ? 'fr' : 'ar';
    localStorage.setItem('lang', currentLang);
    document.documentElement.lang = currentLang;
    document.documentElement.dir  = currentLang === 'ar' ? 'rtl' : 'ltr';
    // Regenerate menu FIRST so newly created spans are present in the DOM
    // before the visibility sync pass runs below.
    generateMenu();
    if (window.I18n && typeof window.I18n.setLanguage === 'function') {
        // setLanguage calls applyTranslations → syncLanguageVisibility on the
        // whole document, which cleans up the hardcoded is-hidden class on
        // every .lang-fr/.lang-ar element including the ones just created.
        window.I18n.setLanguage(currentLang, { persist: true, apply: true });
    } else {
        document.querySelectorAll('.lang-ar').forEach(el => el.style.display = currentLang === 'ar' ? '' : 'none');
        document.querySelectorAll('.lang-fr').forEach(el => el.style.display = currentLang === 'fr' ? '' : 'none');
    }
    populateHeader(currentUser);
    syncShellAccessibility();
    const currentPage = (window.location.hash.replace('#', '') || 'dashboard').split('?')[0];
    updateActiveMenu(currentPage === 'reference-crud' ? 'references' : currentPage);
}

// ===============================
// LOGOUT
// ===============================
async function doLogout() {
    await Api.logout();
    window.location.href = 'login.html';
}

// ===============================
// GLOBAL TOAST (usable from pages)
// ===============================
function showToast(message, type = 'info') {
    if (window.UI && typeof window.UI.showToast === 'function') {
        window.UI.showToast(message, type);
        return;
    }
    console.warn('[backend] UI.showToast unavailable:', message);
}
window.showToast = showToast;

// ===============================
// BACKEND NAMESPACE — exposed helpers for page scripts
// ===============================
window.Backend = {
    /** Returns true if the currently logged-in user has a privileged role (admin/supervisor/controleur) */
    isPrivileged: function () {
        if (!currentUser) return false;
        var roles = currentUser.roles || [];
        return roles.some(function (r) { return _PRIVILEGED.includes(r); });
    },
    /** Returns true if the user can create/manage campaigns (admin or supervisor — controleur excluded) */
    canManageCampaigns: function () {
        if (!currentUser) return false;
        var roles = currentUser.roles || [];
        return roles.includes(ROLES.ADMIN) || roles.includes(ROLES.SUPERVISOR);
    },
    /** Returns true if the user is an admin */
    isAdmin: function () {
        if (!currentUser) return false;
        return (currentUser.roles || []).includes(ROLES.ADMIN);
    },
    /** Returns the current user object (may be null before auth resolves) */
    getCurrentUser: function () { return currentUser; },
};

// ===============================
// PAGE UTILITIES — Reusable Navigation & Refresh
// ===============================

/**
 * Render page action buttons (Back + Refresh) in page header
 * @param {string} containerId - ID of container for buttons  
 * @param {function} refreshCallback - Function to call on refresh (e.g., page load function)
 */
function renderPageNavButtons(containerId, refreshCallback) {
    var container = document.getElementById(containerId);
    if (!container) return;
    
    var buttonsHtml = `
        <button class="app-btn app-btn-muted" onclick="history.back()" title="Retour / رجوع">
            <i class="fas fa-arrow-left"></i>
            <span data-i18n="back">رجوع</span>
        </button>
        <button class="app-btn app-btn-muted" onclick="pageRefresh()" title="Actualiser / تحديث">
            <i class="fas fa-sync-alt"></i>
            <span data-i18n="refresh">تحديث</span>
        </button>
    `;
    
    // Create a temp div to hold the buttons
    var tempDiv = document.createElement('div');
    tempDiv.style.display = 'flex';
    tempDiv.style.gap = '8px';
    tempDiv.innerHTML = buttonsHtml;
    
    // Clear and append
    container.innerHTML = '';
    while (tempDiv.firstChild) {
        container.appendChild(tempDiv.firstChild);
    }
    
    // Apply i18n to newly created elements
    if (window.I18n && typeof window.I18n.applyTranslations === 'function') {
        window.I18n.applyTranslations(container);
    }
    
    // Store refresh callback for use by onclick handler
    window._currentPageRefresh = refreshCallback || function() { location.reload(); };
}

function pageRefresh() {
    if (typeof window._currentPageRefresh === 'function') {
        window._currentPageRefresh();
    } else {
        location.reload();
    }
}

// ===============================
// SPLASH + BOOT
// ===============================
window.addEventListener('load', async () => {
    // Auth check first — if fail, redirect immediately without flash
    const ok = await initAuth();
    if (!ok) return;

    const splashProgress = document.getElementById('splashProgress');
    const splashText     = document.getElementById('splashText');
    const splashScreen   = document.getElementById('splashScreen');

    let progress = 0;
    const interval = setInterval(() => {
        progress += Math.random() * 22;
        if (progress >= 100) {
            progress = 100;
            if (splashProgress) splashProgress.style.width = '100%';
            syncShellAccessibility();
            if (splashText) splashText.textContent = '✅ ' + (window.t ? window.t('app_opening') : 'app_opening');
            clearInterval(interval);
            setTimeout(async () => {
                if (splashScreen) splashScreen.classList.add('fade-out');
                if (splashScreen) splashScreen.setAttribute('aria-busy', 'false');
                setTimeout(async () => {
                    if (splashScreen) splashScreen.style.display = 'none';

                    await loadComponent('header',  'componts/header.html');
                    await loadComponent('sidebar',  'componts/sidebar.html');
                    await loadComponent('footer',   'componts/footer.html');

                    populateHeader(currentUser);
                    generateMenu();
                    syncShellAccessibility();

                    if (window.I18n && typeof window.I18n.setLanguage === 'function') {
                        currentLang = window.I18n.setLanguage(currentLang, { persist: true, apply: true });
                    }
                    document.querySelectorAll('.lang-ar').forEach(el => el.style.display = currentLang === 'ar' ? '' : 'none');
                    document.querySelectorAll('.lang-fr').forEach(el => el.style.display = currentLang === 'fr' ? '' : 'none');

                    router();
                }, 400);
            }, 200);
        } else {
            if (splashProgress) splashProgress.style.width = progress + '%';
            syncShellAccessibility();
            if (splashText) splashText.textContent = `جاري تحميل النظام الإحصائي الوطني 2026... ${Math.round(progress)}%`;
        }
    }, 80);
});