/**
 * api.js — Central API client for Recensement Agricole Platform
 * All backend calls go through this module. Exposed as window.Api.
 */

const API_BASE = (window.APP_CONFIG && window.APP_CONFIG.apiBase) || (window.location.origin + '/api');

const Api = (() => {

    function notifyError(message, silent) {
        if (silent) return;
        const translated = _translateApiError(message);
        if (window.UI && typeof window.UI.showError === 'function') {
            window.UI.showError(translated);
            return;
        }
        if (typeof window.showToast === 'function') {
            window.showToast(translated, 'error');
        }
    }

    // Maps common backend error codes / messages to i18n keys.
    // Keeps Arabic users from seeing English error strings.
    const _ERROR_I18N = {
        Unauthorized:                'error_unauthorized',
        Forbidden:                   'error_forbidden',
        NotFound:                    'error_not_found',
        InternalServerError:         'error_server',
        TooManyRequests:             'error_too_many_requests',
        ServiceUnavailable:          'error_service_unavailable',
        'Could not validate credentials': 'error_unauthorized',
        'Session expirée':           'error_session_expired',
        'Session expirée':           'error_session_expired',
        refresh_failed:              'error_session_expired',
        'Invalid refresh token':     'error_session_expired',
        'Refresh token expired':     'error_session_expired',
        'User not available':        'error_unauthorized',
    };
    function _translateApiError(message) {
        if (!message) return message;
        const key = _ERROR_I18N[message];
        if (key && window.t) return window.t(key) || message;
        return message;
    }

    function toApiUrl(path) {
        if (/^https?:\/\//i.test(path)) return path;
        return `${API_BASE}${path}`;
    }

    async function parseResponseData(res) {
        if (res.status === 204) return null;
        return res.json().catch(() => ({}));
    }

    function toError(data, status, statusText) {
        const err = new Error((data && data.message) || statusText || 'Erreur serveur');
        err.status = status;
        err.error = data && data.error;
        err.detail = data && data.detail;
        return err;
    }

    function normalizeArgs(arg1, arg2, arg3, arg4) {
        // New signature: request('/path', { method, body, auth, silent, retry })
        if (typeof arg1 === 'string' && (arg2 === undefined || typeof arg2 === 'object')) {
            const opts = arg2 || {};
            return {
                path: arg1,
                method: (opts.method || 'GET').toUpperCase(),
                body: opts.body !== undefined ? opts.body : null,
                auth: opts.auth !== false,
                silent: !!opts.silent,
                retry: opts.retry !== false,
                headers: opts.headers || {},
            };
        }

        // Legacy signature: request('GET', '/path', body, _retry)
        return {
            method: String(arg1 || 'GET').toUpperCase(),
            path: arg2,
            body: arg3 !== undefined ? arg3 : null,
            retry: arg4 !== false,
            auth: true,
            silent: false,
            headers: {},
        };
    }

    async function publicGet(path) {
        return request(path, { method: 'GET', auth: false });
    }

    // ─── Token storage (cookies-only + sessionStorage fallback) ───────────────
    const USER_KEY = 'agri_user';
    let memoryTokens = null;
    let _tokenGeneration = 0;

    function getTokens() {
        if (!memoryTokens) {
            try {
                const stored = sessionStorage.getItem('agri_tokens');
                if (stored) memoryTokens = JSON.parse(stored);
            } catch (e) {
                console.warn('[api] Failed to parse tokens from sessionStorage', e);
            }
        }
        return memoryTokens;
    }
    function setTokens(data) {
        memoryTokens = data || null;
        _tokenGeneration++;
        try {
            if (memoryTokens) {
                sessionStorage.setItem('agri_tokens', JSON.stringify(memoryTokens));
            } else {
                sessionStorage.removeItem('agri_tokens');
            }
        } catch (e) {
            console.warn('[api] Failed to persist tokens to sessionStorage', e);
        }
    }
    function clearTokens() {
        setTokens(null);
        // Clean up any legacy localStorage remnants from older app versions
        try {
            localStorage.removeItem('agri_tokens');
            localStorage.removeItem(USER_KEY);
            localStorage.removeItem(USER_KEY + '_time');
        } catch {}
    }
    function getCachedUser() {
        try {
            const cached = JSON.parse(localStorage.getItem(USER_KEY) || 'null');
            const timestamp = localStorage.getItem(USER_KEY + '_time');
            if (!cached || !timestamp) return null;
            const age = Date.now() - Number(timestamp);
            if (age > 30 * 60 * 1000) {
                localStorage.removeItem(USER_KEY);
                localStorage.removeItem(USER_KEY + '_time');
                return null;
            }
            return cached;
        }
        catch { return null; }
    }
    function setCachedUser(u) {
        localStorage.setItem(USER_KEY, JSON.stringify(u));
        localStorage.setItem(USER_KEY + '_time', String(Date.now()));
    }

    // ─── Auto-refresh ─────────────────────────────────────────────────────────
    let _refreshing = null;
    async function _refresh() {
        if (_refreshing) return _refreshing;
        const tokens = getTokens();
        const gen = _tokenGeneration;
        const refreshOpts = {
            method: 'POST',
            credentials: 'include',
        };
        if (tokens?.refresh_token) {
            refreshOpts.headers = { 'Content-Type': 'application/json' };
            refreshOpts.body = JSON.stringify({ refresh_token: tokens.refresh_token });
        }

        _refreshing = fetch(`${API_BASE}/auth/refresh`, refreshOpts).then(async r => {
            if (!r.ok) {
                if (_tokenGeneration === gen) clearTokens();
                throw new Error('refresh_failed');
            }
            const data = await r.json();
            setTokens(data);
            return data;
        }).finally(() => { _refreshing = null; });
        return _refreshing;
    }

    // ─── Core HTTP ────────────────────────────────────────────────────────────
    async function request(arg1, arg2, arg3, arg4) {
        const cfg = normalizeArgs(arg1, arg2, arg3, arg4);
        const tokens = getTokens();

        const headers = Object.assign({}, cfg.headers || {});
        const hasBody = cfg.body !== null && cfg.body !== undefined;
        const isFormData = typeof FormData !== 'undefined' && cfg.body instanceof FormData;

        if (hasBody && !isFormData && !headers['Content-Type']) {
            headers['Content-Type'] = 'application/json';
        }

        const opts = { method: cfg.method, headers, credentials: 'include' };
        
        // Include JWT header if available (dual-mode auth: header + cookies)
        if (cfg.auth && tokens && tokens.access_token) {
            headers['Authorization'] = `Bearer ${tokens.access_token}`;
        }

        if (hasBody) {
            opts.body = isFormData ? cfg.body : JSON.stringify(cfg.body);
        }

        const res = await fetch(toApiUrl(cfg.path), opts);

        if (res.status === 401 && cfg.auth && cfg.retry && !_isAuthEndpoint(cfg.path)) {
            try {
                await _refresh();
                if (!getTokens()) {
                    throw new Error('refresh_failed');
                }
                return request(cfg.path, {
                    method: cfg.method,
                    body: cfg.body,
                    auth: cfg.auth,
                    silent: cfg.silent,
                    retry: false,
                    headers: cfg.headers,
                });
            } catch {
                if (!_isOnLoginPage()) {
                    window.location.href = _loginPath();
                }
                const sessionErr = new Error('Session expirée');
                notifyError(sessionErr.message, cfg.silent);
                throw sessionErr;
            }
        }

        const data = await parseResponseData(res);
        if (!res.ok) {
            const err = toError(data, res.status, res.statusText);
            // Territory guard: redirect agents with no assigned territory
            if (
                res.status === 403 &&
                data &&
                data.detail &&
                data.detail.code === 'NO_TERRITORY_ASSIGNED'
            ) {
                const segs = window.location.pathname
                    .replace(/\/[^/]*$/, '')
                    .split('/')
                    .filter(Boolean);
                const prefix = segs.length ? '../'.repeat(segs.length) : '';
                window.location.href = `${prefix}no-territory.html`;
                throw err;
            }
            notifyError(err.message, cfg.silent);
            throw err;
        }
        return data;
    }

    function _loginPath() {
        // Works when served from any sub-directory depth
        const segs = window.location.pathname.replace(/\/[^/]*$/, '').split('/').filter(Boolean);
        const prefix = segs.length ? '../'.repeat(segs.length) : '';
        return `${prefix}login.html`;
    }

    function _isOnLoginPage() {
        const path = (window.location && window.location.pathname) || '';
        return /(^|\/)login\.html$/i.test(path);
    }

    function _isAuthEndpoint(path) {
        return typeof path === 'string' && /^\/auth\/(refresh|login|logout|logout-all|forgot-password|register|change-password)\b/i.test(path);
    }

    // ─── Public surface ───────────────────────────────────────────────────────
    return {
        isAuthenticated: () => !!getCachedUser(),

        // Auth
        async login(email, password) {
            const data = await request('/auth/login', {
                method: 'POST',
                body: { email, password },
                auth: false,
                retry: false,
                // login page handles friendly messages by status code
                silent: true,
            });
            setTokens(data);
            return data;
        },

        async logout() {
            try { await request('POST', '/auth/logout'); } catch {}
            clearTokens();
        },

        async getMe(force = false, options = {}) {
            if (!force) { const c = getCachedUser(); if (c) return c; }
            const user = await request('/auth/me', {
                method: 'GET',
                silent: !!options.silent,
            });
            setCachedUser(user);
            return user;
        },

        registerUser: (data) => request('POST', '/auth/register', data),
        listUsers: (skip = 0, limit = 200) => request('GET', `/auth/users?skip=${skip}&limit=${limit}`),
        updateUser: (id, data) => request('PUT', `/auth/users/${id}`, data),
        deleteUser: (id) => request('DELETE', `/auth/users/${id}`),
        updateProfile: (data) => request('PUT', '/auth/profile', data),
        changePassword: (currentPassword, newPassword) => request('POST', '/auth/change-password', {
            current_password: currentPassword,
            new_password: newPassword,
        }),

        // Exploitants
        getExploitants:   (skip = 0, limit = 100) => request('GET', `/exploitants/?skip=${skip}&limit=${limit}`),
        getExploitant:    (id)       => request('GET',    `/exploitants/${id}`),
        createExploitant: (data)     => request('POST',   '/exploitants/', data),
        updateExploitant: (id, data) => request('PUT',    `/exploitants/${id}`, data),
        deleteExploitant: (id)       => request('DELETE', `/exploitants/${id}`),

        // Exploitations
        getExploitations:   (skip = 0, limit = 100) => request('GET', `/exploitations/?skip=${skip}&limit=${limit}`),
        getExploitation:    (id)       => request('GET',    `/exploitations/${id}`),
        createExploitation: (data)     => request('POST',   '/exploitations/', data),
        updateExploitation: (id, data) => request('PUT',    `/exploitations/${id}`, data),
        deleteExploitation: (id)       => request('DELETE', `/exploitations/${id}`),
        getExploitationAccessibilites: (id) => request('GET', `/exploitations/${id}/accessibilites`),
        addExploitationAccessibilite: (id, accessibiliteId) => request('POST', `/exploitations/${id}/accessibilites`, {
            exploitation_id: Number(id),
            accessibilite_id: Number(accessibiliteId),
        }),
        removeExploitationAccessibilite: (id, accessibiliteId) => request('DELETE', `/exploitations/${id}/accessibilites/${accessibiliteId}`),
        getExploitationSourcesEnergie: (id) => request('GET', `/exploitations/${id}/sources-energie`),
        addExploitationSourceEnergie: (id, typeSourceId) => request('POST', `/exploitations/${id}/sources-energie`, {
            exploitation_id: Number(id),
            type_source_id: Number(typeSourceId),
        }),
        removeExploitationSourceEnergie: (id, typeSourceId) => request('DELETE', `/exploitations/${id}/sources-energie/${typeSourceId}`),
        getExploitationsGeoJSON: (params = {}) => {
            const q = new URLSearchParams(
                Object.fromEntries(Object.entries(params).filter(([, v]) => v != null))
            ).toString();
            return request('GET', `/exploitations/geojson${q ? '?' + q : ''}`);
        },

        // Campagnes & Recensements
        getCampagnes:      ()         => request('GET',    '/campaigns/'),
        createCampagne:    (data)     => request('POST',   '/campaigns/', data),
        updateCampagne:    (id, data) => request('PUT',    `/campaigns/${id}`, data),
        deleteCampagne:    (id)       => request('DELETE', `/campaigns/${id}`),

        getRecensements:   (options = {}) => {
            const params = new URLSearchParams();
            params.set('skip', String(options.skip || 0));
            params.set('limit', String(options.limit || 100));
            if (options.campagne_id != null) params.set('campagne_id', String(options.campagne_id));
            if (options.status_id != null) params.set('status_id', String(options.status_id));
            return request('GET', `/recensements/?${params.toString()}`);
        },
        getRecensement:    (id)       => request('GET',    `/recensements/${id}`),
        createRecensement: (data)     => request('POST',   '/recensements/', data),
        updateRecensement: (id, data) => request('PUT',    `/recensements/${id}`, data),
        deleteRecensement: (id)       => request('DELETE', `/recensements/${id}`),
        getAuditLogs: (params = {}) => {
            const q = new URLSearchParams(
                Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== ''))
            ).toString();
            return request('GET', `/audit${q ? '?' + q : ''}`);
        },
        getAuditLogsByEntity: (entityType, entityId, params = {}) => {
            const q = new URLSearchParams(
                Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== ''))
            ).toString();
            return request('GET', `/audit/${encodeURIComponent(entityType)}/${encodeURIComponent(entityId)}${q ? '?' + q : ''}`);
        },
        getAnomalies: (params = {}) => {
            const q = new URLSearchParams(
                Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== ''))
            ).toString();
            return request('GET', `/anomalies${q ? '?' + q : ''}`);
        },
        getAnomaliesByExploitation: (exploitationId, params = {}) => {
            const q = new URLSearchParams(
                Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== ''))
            ).toString();
            return request('GET', `/anomalies/exploitation/${encodeURIComponent(exploitationId)}${q ? '?' + q : ''}`);
        },
        reviewAnomaly: (anomalyId, supervisorReviewed = true) => request('POST', `/anomalies/${anomalyId}/review`, {
            supervisor_reviewed: !!supervisorReviewed,
        }),
        getLoginAttempts: (params = {}) => {
            const q = new URLSearchParams(
                Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== ''))
            ).toString();
            return request('GET', `/login-monitoring/attempts${q ? '?' + q : ''}`);
        },
        getSuspiciousLoginActivity: (params = {}) => {
            const q = new URLSearchParams(
                Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== ''))
            ).toString();
            return request('GET', `/login-monitoring/suspicious-activity${q ? '?' + q : ''}`);
        },
        getCultures: (recensementId) => {
            if (recensementId == null) {
                return Promise.reject(new Error('recensementId is required for getCultures'));
            }
            const query = `?recensement_id=${Number(recensementId)}`;
            return request('GET', `/cultures/${query}`);
        },
        getArbres: (recensementId) => {
            if (recensementId == null) {
                return Promise.reject(new Error('recensementId is required for getArbres'));
            }
            const query = `?recensement_id=${Number(recensementId)}`;
            return request('GET', `/arbres/${query}`);
        },

        // Blocks
        getBlocks: (skip = 0, limit = 100) => request('GET', `/blocks/?skip=${skip}&limit=${limit}`),
        getBlock: (id) => request('GET', `/blocks/${id}`),
        getBlocksByExploitation: (exploitationId) => request('GET', `/blocks/exploitation/${exploitationId}`),
        createBlock: (data) => request('POST', '/blocks/', data),
        updateBlock: (id, data) => request('PUT', `/blocks/${id}`, data),
        deleteBlock: (id) => request('DELETE', `/blocks/${id}`),

        // References — public GET, no token needed
        getApiBase:        ()         => API_BASE,
        getWilayas:        ()         => publicGet('/wilayas/'),
        getRecensementStatuses: ()    => publicGet('/recensement_statuss/'),
        getWilayasGeoJSON: (params={})=> {
            const q = new URLSearchParams(params).toString();
            return publicGet(`/wilayas/geojson${q ? '?' + q : ''}`);
        },
        getCommunes:    (wilayaId = null, skip = 0, limit = 500) => {
            const path = wilayaId
                ? `/communes/wilaya/${wilayaId}`
                : `/communes/?skip=${skip}&limit=${limit}`;
            return publicGet(path);
        },
        getTypeCultures: () => publicGet('/type_cultures/'),
        getTypeAnimaux:  () => publicGet('/type_animals/'),
        getModeStockageEaux: () => publicGet('/mode_stockage_eaus/'),
        getModeExploitations: () => publicGet('/mode_exploitations/'),
        getStatutTerres: () => publicGet('/statut_terres/'),

            // Error Logging
            logError: async (errorData = {}) => {
                const payload = {
                    message: errorData.message || 'Unknown error',
                    stack: errorData.stack || '',
                    url: window.location.href,
                    userAgent: navigator.userAgent,
                    timestamp: new Date().toISOString(),
                    user_id: (() => { try { return (getCachedUser() || {}).id; } catch { return null; } })(),
                    ...errorData
                };
                try {
                    return await request('/logs/', {
                        method: 'POST',
                        body: payload,
                        silent: true,
                        auth: false,
                        retry: false,
                    });
                } catch (e) {
                    console.error('Failed to log error:', e);
                    return null;
                }
            },

        // Low-level access
        request,
        getTokens,
        clearTokens,
        getCachedUser,
        setCachedUser,

        // Territory & Permissions (Admin only)
        getUserTerritories:   (userId)           => request('GET',    `/auth/users/${userId}/territories`),
        getMyTerritories:     ()                 => request('GET',    '/auth/me/territories'),
        addUserTerritory:     (userId, data)      => request('POST',   `/auth/users/${userId}/territories`, data),
        deleteUserTerritory:  (userId, terrId)    => request('DELETE', `/auth/users/${userId}/territories/${terrId}`, null, false),
        getCampaignTerritories:  (campId)          => request('GET',    `/campaigns/${campId}/territories`),
        addCampaignTerritory:    (campId, wilayaId) => request('POST',   `/campaigns/${campId}/territories`, { wilaya_id: wilayaId }),
        removeCampaignTerritory: (campId, wilayaId) => request('DELETE', `/campaigns/${campId}/territories/${wilayaId}`, null, false),
        getUserPermissions:   (userId)            => request('GET',    `/auth/users/${userId}/permissions`),
        updateUserPermissions:(userId, data)      => request('PUT',    `/auth/users/${userId}/permissions`, data),
        getCampagneTerritories: (campaignId)      => request('GET',    `/auth/campaigns/${campaignId}/territories`),
        addCampagneTerritory: (campaignId, data)  => request('POST',   `/auth/campaigns/${campaignId}/territories`, data),
        deleteCampagneTerritory:(campaignId, id)  => request('DELETE', `/auth/campaigns/${campaignId}/territories/${id}`, null, false),
    };
})();

window.Api = Api;
