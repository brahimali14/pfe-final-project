/**
 * Chart Factory Module
 * Manages Chart.js instances to prevent memory leaks and canvas overlaps
 */
const ChartFactory = (() => {
    // Map to track active chart instances by canvasId
    const chartInstances = new Map();

    /**
     * Creates or updates a chart on the specified canvas
     * @param {string} canvasId - ID of the canvas element
     * @param {Object} config - Chart.js configuration object
     * @param {Object} extras - Optional extras { alert: boolean }
     * @returns {Chart} Chart.js instance
     */
    const create = (canvasId, config, extras = {}) => {
        const canvas = document.getElementById(canvasId);
        if (!canvas) {
            console.error(`Canvas with id '${canvasId}' not found`);
            return null;
        }

        const container = canvas.closest('.chart-container');

        // Detect empty data: no labels or all-zero data
        let hasData = false;
        if (config?.data?.labels && Array.isArray(config.data.labels) && config.data.labels.length > 0) {
            if (config?.data?.datasets && Array.isArray(config.data.datasets)) {
                for (const dataset of config.data.datasets) {
                    if (dataset.data && Array.isArray(dataset.data)) {
                        // Check if at least one value is non-null and > 0
                        if (dataset.data.some(val => val !== null && val !== undefined && val !== '' && Number(val) > 0)) {
                            hasData = true;
                            break;
                        }
                    }
                }
            }
        }

        if (!hasData) {
            // Destroy any existing chart on this canvas
            if (chartInstances.has(canvasId)) {
                const existingChart = chartInstances.get(canvasId);
                if (existingChart && typeof existingChart.destroy === 'function') {
                    existingChart.destroy();
                }
                chartInstances.delete(canvasId);
            }

            // Show empty-state message
            if (container) {
                const lang = (typeof FilterState !== 'undefined' && FilterState.getState().lang) || 'fr';
                const msg = lang === 'ar' ? 'لا توجد بيانات' : 'Aucune donnée disponible';
                canvas.style.display = 'none';
                // Remove previous empty message if any
                const prev = container.querySelector('.g9-chart-empty');
                if (prev) prev.remove();
                const emptyDiv = document.createElement('div');
                emptyDiv.className = 'g9-chart-empty';
                emptyDiv.style.cssText = 'display:flex;align-items:center;justify-content:center;height:100%;min-height:200px;color:var(--text-secondary,#999);font-size:14px;font-weight:600;letter-spacing:0.3px;';
                emptyDiv.textContent = msg;
                container.appendChild(emptyDiv);
            }
            return null;
        }

        // Data is valid — ensure canvas is visible and remove any previous empty message
        canvas.style.display = '';
        if (container) {
            const prev = container.querySelector('.g9-chart-empty');
            if (prev) prev.remove();
        }

        // If a chart already exists on this canvas, destroy it first
        if (chartInstances.has(canvasId)) {
            const existingChart = chartInstances.get(canvasId);
            if (existingChart && typeof existingChart.destroy === 'function') {
                existingChart.destroy();
            }
            chartInstances.delete(canvasId);
        }

        // Create new chart instance
        try {
            const ctx = canvas.getContext('2d');
            
            const lang = (typeof FilterState !== 'undefined' && FilterState.getState().lang) || 'fr';
            const isAr = lang === 'ar';
            // Always use fr-FR to ensure standard Latin digits (5789 instead of Arabic digits)
            const numberFormat = new Intl.NumberFormat('fr-FR');

            // 1. Unify Chart Sizes
            if (container) {
                container.style.height = '320px';
                container.style.minHeight = '320px';
                container.style.position = 'relative'; // Required for maintainAspectRatio: false
            }

            // Ensure options exists
            config.options = config.options || {};
            config.options.maintainAspectRatio = false;

            // RTL support
            if (isAr) {
                config.options.rtl = true;
            }

            // 2. Standardize Colors (No Random Colors)
            const globalPalette = ['#1C4B2D', '#D4AF37', '#2E6B3E', '#4F8A8B', '#E6C200', '#E94F37'];
            if (config.data && Array.isArray(config.data.datasets)) {
                config.data.datasets.forEach((dataset, index) => {
                    if (config.type === 'bar' || config.type === 'line') {
                        // PRIMARY for 1st dataset, SECONDARY for 2nd, then cycle ACCENT
                        dataset.backgroundColor = index === 0 ? '#1C4B2D' : (index === 1 ? '#D4AF37' : globalPalette[index % globalPalette.length]);
                        dataset.borderColor = dataset.backgroundColor;
                        
                        // Dynamic bar width
                        if (config.type === 'bar') {
                            dataset.barPercentage = 0.5;
                            dataset.categoryPercentage = 0.6;
                            dataset.maxBarThickness = 40;
                        }
                    } else if (config.type === 'pie' || config.type === 'doughnut') {
                        dataset.backgroundColor = globalPalette;
                        dataset.borderColor = '#ffffff';
                        dataset.borderWidth = 2;
                    }
                });
            }

            // Helper to format numeric ranges securely in RTL
            const formatLabel = (label) => {
                if (typeof label !== 'string') return label;
                
                // Match standard range: "18-29", "18 - 29"
                const rangeMatch = label.match(/^(\d+)\s*[-]\s*(\d+)$/);
                if (rangeMatch) {
                    let num1 = parseInt(rangeMatch[1], 10);
                    let num2 = parseInt(rangeMatch[2], 10);
                    // Ensure min -> max order
                    const min = Math.min(num1, num2);
                    const max = Math.max(num1, num2);
                    // Force RTL direction overrides: LRE (U+202A) number PDF (U+202C) EN-DASH (–) LRE number PDF
                    return `\u202A${numberFormat.format(min)}\u202C – \u202A${numberFormat.format(max)}\u202C`;
                }

                // Match single boundary: "65+"
                const plusMatch = label.match(/^(\d+)\s*\+$/);
                if (plusMatch) {
                    const val = parseInt(plusMatch[1], 10);
                    return `\u202A${numberFormat.format(val)}\u202C+`;
                }

                // Match inequality: "> 65", "< 20"
                const gtMatch = label.match(/^([><])\s*(\d+)$/);
                if (gtMatch) {
                    const operator = gtMatch[1];
                    const val = parseInt(gtMatch[2], 10);
                    return `\u202A${operator}\u202C \u202A${numberFormat.format(val)}\u202C`;
                }

                return label;
            };

            // Apply label formatting if Arabic
            if (isAr && config.data && Array.isArray(config.data.labels)) {
                config.data.labels = config.data.labels.map(formatLabel);
            }

            // 3 & 4. Typography & Formatting Consistency
            const defaultFont = {
                family: isAr ? "'Cairo', 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif" : "'Inter', 'Roboto', 'Helvetica Neue', Arial, sans-serif",
                size: 13
            };

            // Global Typography for title and legend
            config.options.plugins = config.options.plugins || {};
            if (config.options.plugins.title && config.options.plugins.title.display) {
                config.options.plugins.title.font = {
                    ...defaultFont,
                    size: 18,
                    weight: 600
                };
            }
            if (config.options.plugins.legend) {
                config.options.plugins.legend.labels = config.options.plugins.legend.labels || {};
                config.options.plugins.legend.labels.font = defaultFont;
            }

            // Global Tooltips + Arabic Number Formatting
            config.options.plugins.tooltip = config.options.plugins.tooltip || {};
            config.options.plugins.tooltip.titleFont = { ...defaultFont, size: 14, weight: 600 };
            config.options.plugins.tooltip.bodyFont = defaultFont;
            config.options.plugins.tooltip.callbacks = config.options.plugins.tooltip.callbacks || {};
            
            if (!config.options.plugins.tooltip.callbacks.label) {
                config.options.plugins.tooltip.callbacks.label = function(context) {
                    let label = context.dataset.label || '';
                    if (label) label += ': ';
                    const val = context.raw;
                    if (val !== null && val !== undefined && typeof val === 'number') {
                        // Use Math.abs to handle mirrored bar charts gracefully
                        label += numberFormat.format(Math.abs(val));
                    } else if (val !== null && val !== undefined) {
                        label += val;
                    }
                    return label;
                };
            }

            // Axis formatting + Arabic Number Formatting
            if (config.options.scales) {
                Object.keys(config.options.scales).forEach(axisKey => {
                    const scale = config.options.scales[axisKey];
                    if (scale) {
                        scale.ticks = scale.ticks || {};
                        scale.ticks.font = defaultFont;
                        
                        scale.ticks.callback = function(value, index, values) {
                            if (this.type === 'category') {
                                const label = this.getLabelForValue(value);
                                return isAr ? formatLabel(label) : label;
                            } else if (typeof value === 'number') {
                                // Format as absolute value for mirrored charts
                                return numberFormat.format(Math.abs(value));
                            }
                            return value;
                        };
                    }
                });
            }

            const newChart = new Chart(ctx, config);
            chartInstances.set(canvasId, newChart);
            return newChart;
        } catch (error) {
            console.error(`Failed to create chart on canvas '${canvasId}':`, error);
            return null;
        }
    };

    /**
     * Gets an existing chart instance by canvasId
     * @param {string} canvasId - ID of the canvas element
     * @returns {Chart|null} Chart.js instance or null if not found
     */
    const get = (canvasId) => {
        return chartInstances.get(canvasId) || null;
    };

    /**
     * Destroys a chart instance and removes it from tracking
     * @param {string} canvasId - ID of the canvas element
     * @returns {boolean} True if chart was destroyed, false if not found
     */
    const destroy = (canvasId) => {
        if (chartInstances.has(canvasId)) {
            const chart = chartInstances.get(canvasId);
            if (chart && typeof chart.destroy === 'function') {
                chart.destroy();
            }
            chartInstances.delete(canvasId);
            return true;
        }
        return false;
    };

    /**
     * Destroys all tracked chart instances
     */
    const destroyAll = () => {
        chartInstances.forEach((chart, canvasId) => {
            if (chart && typeof chart.destroy === 'function') {
                chart.destroy();
            }
        });
        chartInstances.clear();
    };

    /**
     * Returns all tracked chart instances
     * @returns {Map} Map of active chart instances
     */
    const getAll = () => chartInstances;

    // Public API
    return {
        create,
        get,
        getAll,
        destroy,
        destroyAll
    };
})();