(function () {
    function getLanguage() {
        if (window.I18n && typeof window.I18n.getLanguage === 'function') {
            return window.I18n.getLanguage();
        }
        return document.documentElement.lang || 'fr';
    }

    function getLocale(lang) {
        return lang === 'ar' ? 'ar-DZ' : 'fr-FR';
    }

    function formatDate(value, options) {
        var cfg = options || {};
        var empty = cfg.empty != null ? String(cfg.empty) : '--';
        if (value == null || value === '') return empty;
        var date = value instanceof Date ? value : new Date(value);
        if (Number.isNaN(date.getTime())) return String(value).slice(0, 10) || empty;
        var locale = cfg.locale || getLocale(getLanguage());
        return date.toLocaleDateString(locale);
    }

    function formatDateTime(value, options) {
        var cfg = options || {};
        var empty = cfg.empty != null ? String(cfg.empty) : '--';
        if (value == null || value === '') return empty;
        var date = value instanceof Date ? value : new Date(value);
        if (Number.isNaN(date.getTime())) return String(value) || empty;
        var locale = cfg.locale || getLocale(getLanguage());
        return date.toLocaleString(locale);
    }

    window.I18nFormatters = {
        formatDate: formatDate,
        formatDateTime: formatDateTime,
    };
})();