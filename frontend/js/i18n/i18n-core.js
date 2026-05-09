(function () {
    function normalizeLang(lang) {
        var v = (lang || '').toLowerCase();
        return v.startsWith('ar') ? 'ar' : 'fr';
    }

    function getLanguage() {
        return normalizeLang(localStorage.getItem('lang') || document.documentElement.lang || 'fr');
    }

    function setLanguage(lang, options) {
        var opt = options || {};
        var normalized = normalizeLang(lang);
        if (opt.persist !== false) localStorage.setItem('lang', normalized);

        document.documentElement.lang = normalized;
        document.documentElement.dir = normalized === 'ar' ? 'rtl' : 'ltr';
        if (document.body) document.body.classList.toggle('rtl', normalized === 'ar');

        if (opt.apply !== false) applyTranslations(document);

        // Notify dynamically rendered pages so they can rebuild text content
        // that is not directly bound with data-i18n attributes.
        if (typeof window.dispatchEvent === 'function') {
            window.dispatchEvent(new CustomEvent('app:language-changed', {
                detail: { lang: normalized }
            }));
        }
        return normalized;
    }

    function t(key) {
        var lang = getLanguage();
        var ui = window.UI_LABELS && window.UI_LABELS[key];
        if (ui && ui[lang]) return ui[lang];

        var field = window.FIELD_LABELS && window.FIELD_LABELS[key];
        if (field && field[lang]) return field[lang];

        return key;
    }

    function syncLanguageVisibility(scope, lang) {
        scope.querySelectorAll('.lang-ar').forEach(function (el) {
            var visible = lang === 'ar';
            el.classList.toggle('is-hidden', !visible);
            el.style.display = visible ? '' : 'none';
        });

        scope.querySelectorAll('.lang-fr').forEach(function (el) {
            var visible = lang === 'fr';
            el.classList.toggle('is-hidden', !visible);
            el.style.display = visible ? '' : 'none';
        });
    }

    function applyTranslations(root) {
        var scope = root || document;
        var lang = getLanguage();

        syncLanguageVisibility(scope, lang);

        scope.querySelectorAll('[data-i18n]').forEach(function (el) {
            var key = el.getAttribute('data-i18n');
            if (!key) return;
            el.textContent = t(key);
        });

        scope.querySelectorAll('[data-i18n-placeholder]').forEach(function (el) {
            var key = el.getAttribute('data-i18n-placeholder');
            if (!key) return;
            el.setAttribute('placeholder', t(key));
        });

        scope.querySelectorAll('[data-i18n-title]').forEach(function (el) {
            var key = el.getAttribute('data-i18n-title');
            if (!key) return;
            el.setAttribute('title', t(key));
        });

        // Backward-compatible support for existing markup with data-fr/data-ar.
        scope.querySelectorAll('[data-fr][data-ar]').forEach(function (el) {
            var translated = el.getAttribute('data-' + lang);
            if (translated) el.textContent = translated;
        });

        scope.querySelectorAll('[data-placeholder-fr][data-placeholder-ar]').forEach(function (el) {
            var key = lang === 'ar' ? 'data-placeholder-ar' : 'data-placeholder-fr';
            var translated = el.getAttribute(key);
            if (translated) el.setAttribute('placeholder', translated);
        });
    }

    function resolveFieldLabel(fieldName, fallbackLabel) {
        var lang = getLanguage();
        var mapped = window.FIELD_LABELS && window.FIELD_LABELS[fieldName];
        if (mapped && mapped[lang]) return mapped[lang];
        return fallbackLabel || fieldName;
    }

    window.I18n = {
        t: t,
        getLanguage: getLanguage,
        setLanguage: setLanguage,
        applyTranslations: applyTranslations,
        syncLanguageVisibility: syncLanguageVisibility,
        resolveFieldLabel: resolveFieldLabel,
    };

    window.t = t;
    window.applyTranslations = applyTranslations;
    window.resolveFieldLabel = resolveFieldLabel;
})();
