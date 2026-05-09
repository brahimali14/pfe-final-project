/**
 * index_stats.js
 * Dynamic statistics loader for institutional landing page
 * Fetches overview statistics from API and updates DOM
 */

(function () {
    'use strict';

    const STATS_ENDPOINT = '/statistics/overview';
    const STATS_CACHE_KEY = 'v2_stats_cache';
    const STATS_CACHE_TTL = 5 * 60 * 1000; // 5 minutes in milliseconds

    /**
     * Fetch statistics from API
     */
    async function fetchStatistics() {
        try {
            // Try to load from cache first
            const cached = getCachedStats();
            if (cached) {
                return cached;
            }

            // Fetch from API
            if (typeof Api === 'undefined' || typeof Api.request !== 'function') {
                console.warn('[index_stats] Api not available, using fallback');
                return getFallbackStats();
            }

            const data = await Api.request(STATS_ENDPOINT, {
                method: 'GET',
                auth: false,
                silent: true
            });

            // Cache the result
            if (data) {
                setCachedStats(data);
                return data;
            }

            return getFallbackStats();
        } catch (error) {
            console.warn('[index_stats] Error fetching statistics:', error);
            return getFallbackStats();
        }
    }

    /**
     * Get cached statistics if still valid
     */
    function getCachedStats() {
        try {
            const cached = localStorage.getItem(STATS_CACHE_KEY);
            if (!cached) return null;

            const { data, timestamp } = JSON.parse(cached);
            const age = Date.now() - timestamp;

            if (age < STATS_CACHE_TTL) {
                return data;
            }

            localStorage.removeItem(STATS_CACHE_KEY);
            return null;
        } catch {
            return null;
        }
    }

    /**
     * Cache statistics with timestamp
     */
    function setCachedStats(data) {
        try {
            localStorage.setItem(STATS_CACHE_KEY, JSON.stringify({
                data: data,
                timestamp: Date.now()
            }));
        } catch {
            // Silently fail if storage not available
        }
    }

    /**
     * Fallback statistics (displayed when API unavailable)
     */
    function getFallbackStats() {
        return {
            exploitations: 12450,
            exploitants: 9800,
            surface_total: 2450000,
            livestock_total: 785000
        };
    }

    /**
     * Format large number with K/M suffix
     */
    function formatNumber(num) {
        const n = parseInt(num, 10);
        if (isNaN(n)) return '—';
        if (n >= 1000000) {
            return (n / 1000000).toFixed(1).replace('.0', '') + 'M';
        }
        if (n >= 1000) {
            return (n / 1000).toFixed(1).replace('.0', '') + 'K';
        }
        return n.toLocaleString();
    }

    /**
     * Animate number count-up
     */
    function animateNumber(element, finalValue, duration = 1500) {
        const startValue = 0;
        const startTime = Date.now();
        const numVal = parseInt(finalValue, 10);

        function updateFrame() {
            const elapsed = Date.now() - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const currentValue = Math.floor(startValue + (numVal - startValue) * progress);
            element.textContent = formatNumber(currentValue);

            if (progress < 1) {
                requestAnimationFrame(updateFrame);
            } else {
                element.textContent = formatNumber(numVal);
            }
        }

        requestAnimationFrame(updateFrame);
    }

    /**
     * Update statistics in DOM
     */
    function updateStatistics(data) {
        const statElements = {
            exploitations: document.getElementById('stat-exploitations'),
            exploitants: document.getElementById('stat-exploitants'),
            surface: document.getElementById('stat-surface'),
            livestock: document.getElementById('stat-livestock')
        };

        // Map API keys to DOM elements
        const statMap = {
            exploitations: data.exploitations,
            exploitants: data.exploitants,
            surface: data.surface_total,
            livestock: data.livestock_total
        };

        Object.entries(statMap).forEach(([key, value]) => {
            const element = statElements[key];
            if (element && value !== undefined && value !== null) {
                animateNumber(element, value);
            }
        });

        // Hide loading notice if present
        const loadingNotice = document.getElementById('v2-stat-notice');
        if (loadingNotice) {
            loadingNotice.style.display = 'none';
        }
    }

    /**
     * Initialize statistics display
     */
    async function init() {
        // Check if we're on a page with stats
        const statsGrid = document.getElementById('v2-stats-grid');
        if (!statsGrid) return;

        // Show loading notice
        const loadingNotice = document.getElementById('v2-stat-notice');
        if (loadingNotice) {
            loadingNotice.style.display = 'block';
        }

        // Fetch and display statistics
        const stats = await fetchStatistics();
        updateStatistics(stats);
    }

    /**
     * Use IntersectionObserver to lazy-load stats when section becomes visible
     */
    function setupLazyLoad() {
        const statsSection = document.querySelector('.section-statistics');
        if (!statsSection) return;

        const hasIntersectionObserver = 'IntersectionObserver' in window;
        if (!hasIntersectionObserver) {
            // Fallback: immediately init if IntersectionObserver not supported
            init();
            return;
        }

        let initialized = false;
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting && !initialized) {
                    initialized = true;
                    init();
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.1 });

        observer.observe(statsSection);
    }

    /**
     * Run on document ready
     */
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', setupLazyLoad);
    } else {
        setupLazyLoad();
    }

})();
