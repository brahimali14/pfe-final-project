/**
 * index_bootstrap_v2.js
 * Bootstrap logic for the new institutional landing page (v2)
 * No inline scripts - all DOM interaction here with proper event listeners
 */

(function () {
    'use strict';

    let currentLang = 'fr';

    /**
     * Initialize language system
     */
    function initLanguage() {
        if (window.I18n && typeof window.I18n.getLanguage === 'function') {
            currentLang = window.I18n.getLanguage();
        } else {
            currentLang = localStorage.getItem('lang') || 'fr';
            document.documentElement.lang = currentLang;
            document.documentElement.dir = currentLang === 'ar' ? 'rtl' : 'ltr';
        }
    }

    /**
     * Toggle language handler (replace inline onclick)
     */
    function setupLanguageToggle() {
        const langToggleBtn = document.getElementById('lang-toggle-v2');
        if (!langToggleBtn) return;

        langToggleBtn.addEventListener('click', function () {
            currentLang = currentLang === 'fr' ? 'ar' : 'fr';
            if (window.I18n && typeof window.I18n.setLanguage === 'function') {
                window.I18n.setLanguage(currentLang, { persist: true, apply: true });
            } else {
                localStorage.setItem('lang', currentLang);
                document.documentElement.lang = currentLang;
                document.documentElement.dir = currentLang === 'ar' ? 'rtl' : 'ltr';
                if (window.I18n && typeof window.I18n.applyTranslations === 'function') {
                    window.I18n.applyTranslations(document);
                }
            }
        });

        langToggleBtn.setAttribute('aria-label', currentLang === 'fr' ? 'Switch to Arabic' : 'بدّل إلى الفرنسية');
    }

    /**
     * Update login button state based on auth status
     */
    function syncLoginButtonState() {
        const loginBtn = document.getElementById('header-login-btn-v2');
        const accessCta = document.getElementById('access-cta-v2');
        
        if (!loginBtn && !accessCta) return;

        const isAuthenticated = (window.Api && typeof Api.getCachedUser === 'function')
            ? !!Api.getCachedUser()
            : false;

        if (isAuthenticated) {
            if (loginBtn) {
                loginBtn.href = 'master.html#dashboard';
                loginBtn.querySelector('i').className = ''; loginBtn.querySelector('i').setAttribute('data-lucide', 'chart-line');
                const label = loginBtn.querySelector('[data-i18n]');
                if (label) {
                    label.dataset.i18n = 'dashboard';
                    label.textContent = window.t ? window.t('dashboard') : (currentLang === 'ar' ? 'لوحة التحكم' : 'Dashboard');
                }
            }
            if (accessCta) {
                accessCta.href = 'master.html#dashboard';
                const label = accessCta.querySelector('[data-i18n]');
                if (label) {
                    label.textContent = window.t ? window.t('dashboard') : (currentLang === 'ar' ? 'لوحة التحكم' : 'Dashboard');
                }
            }
        }
    }

    /**
     * Setup smooth scroll navigation
     */
    function setupSmoothScroll() {
        document.addEventListener('click', function (e) {
            const href = e.target.closest('a[href^="#"]');
            if (!href) return;

            const targetId = href.getAttribute('href');
            const target = document.querySelector(targetId);
            if (!target) return;

            e.preventDefault();
            target.scrollIntoView({ behavior: 'smooth' });
        });
    }

    /**
     * Setup skip navigation link functionality
     */
    function setupSkipLink() {
        const skipLink = document.querySelector('.skip-link');
        if (!skipLink) return;

        skipLink.addEventListener('click', function (e) {
            e.preventDefault();
            const mainContent = document.getElementById('main-content');
            if (mainContent) {
                mainContent.focus();
                mainContent.scrollIntoView({ behavior: 'smooth' });
            }
        });
    }

    /**
     * Setup keyboard accessibility for buttons
     */
    function setupKeyboardA11y() {
        const buttons = document.querySelectorAll('button, a[role="button"]');
        buttons.forEach(btn => {
            btn.addEventListener('keydown', function (e) {
                if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    this.click();
                }
            });
        });
    }

    /**
     * Initialize on DOM ready
     */
    function init() {
        initLanguage();
        setupLanguageToggle();
        syncLoginButtonState();
        setupSmoothScroll();
        setupSkipLink();
        setupKeyboardA11y();

        // Apply i18n translations
        if (window.I18n && typeof window.I18n.applyTranslations === 'function') {
            window.I18n.applyTranslations(document);
        }

        // Listen for language changes
        window.addEventListener('app:language-changed', function () {
            syncLoginButtonState();
        });

        console.log('🌱 Index v2 page initialized');
    }

    // Run on DOM ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

})();
