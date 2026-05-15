/**
 * lucide-converter.js — Replaces Font Awesome icons with Lucide icons at runtime.
 * Mapping: Font Awesome class → Lucide icon name
 */
(function () {
  var FA_TO_LUCIDE = {
    // Navigation / UI
    'fa-home': 'home',
    'fa-arrow-left': 'arrow-left',
    'fa-arrow-right': 'arrow-right',
    'fa-chevron-down': 'chevron-down',
    'fa-chevron-up': 'chevron-up',
    'fa-chevron-left': 'chevron-left',
    'fa-chevron-right': 'chevron-right',
    'fa-rotate-right': 'rotate-cw',
    'fa-sync-alt': 'sync',
    'fa-times': 'x',
    'fa-check': 'check',
    'fa-plus': 'plus',
    'fa-save': 'save',
    'fa-copy': 'copy',
    'fa-download': 'download',
    'fa-upload': 'upload',
    'fa-search': 'search',
    'fa-filter': 'filter',
    'fa-times-circle': 'x-circle',
    'fa-check-circle': 'check-circle',
    'fa-info-circle': 'info',
    'fa-question-circle': 'help-circle',
    'fa-cog': 'settings',
    'fa-magic': 'wand-sparkles',
    'fa-pen': 'pen',
    'fa-eye': 'eye',
    'fa-edit': 'pencil',
    'fa-trash': 'trash-2',
    'fa-list': 'list',
    'fa-list-alt': 'list',
    'fa-clipboard-list': 'clipboard-list',
    'fa-layer-group': 'layers',
    'fa-folder-open': 'folder-open',
    'fa-file-csv': 'file-text',

    // User / people
    'fa-user': 'user',
    'fa-users': 'users',
    'fa-user-plus': 'user-plus',
    'fa-user-cog': 'user-cog',
    'fa-user-shield': 'user-shield',
    'fa-user-friends': 'users',
    'fa-id-card': 'id-card',
    'fa-id-badge': 'badge-id',

    // Security
    'fa-lock': 'lock',
    'fa-unlock-alt': 'lock-open',
    'fa-shield-alt': 'shield',
    'fa-shield-halved': 'shield-half',

    // Communication
    'fa-envelope': 'mail',
    'fa-comment-dots': 'message-circle',
    'fa-phone-alt': 'phone',
    'fa-phone': 'phone',
    'fa-wifi': 'wifi',
    'fa-globe': 'globe',

    // Agriculture / nature
    'fa-leaf': 'leaf',
    'fa-seedling': 'sprout',
    'fa-tractor': 'tractor',
    'fa-paw': 'paw-print',
    'fa-water': 'droplets',
    'fa-tint': 'droplet',
    'fa-mountain': 'mountain',
    'fa-sun': 'sun',

    // Map / location
    'fa-map': 'map',
    'fa-map-marker-alt': 'map-pin',
    'fa-map-marked-alt': 'map-pin',
    'fa-map-pin': 'map-pin',

    // Charts / data
    'fa-chart-line': 'chart-line',
    'fa-chart-bar': 'chart-bar',
    'fa-chart-pie': 'chart-pie',
    'fa-database': 'database',
    'fa-gauge': 'gauge',
    'fa-tachometer-alt': 'gauge',

    // Calendar
    'fa-calendar-alt': 'calendar',
    'fa-calendar-check': 'calendar-check',
    'fa-calendar-plus': 'calendar-plus',
    'fa-calendar-times': 'calendar-x',

    // Misc
    'fa-flag': 'flag',
    'fa-building': 'building',
    'fa-briefcase': 'briefcase',
    'fa-warehouse': 'warehouse',
    'fa-home': 'home',
    'fa-sign-in-alt': 'log-in',
    'fa-sign-out-alt': 'log-out',
    'fa-exclamation-triangle': 'triangle-alert',
    'fa-spinner': 'loader-circle',
    'fa-hashtag': 'hash',
    'fa-venus': 'venus',
    'fa-venus-mars': 'venus-and-mars',
    'fa-landmark': 'landmark',
    'fa-book': 'book',
    'fa-map': 'map',

    // Social brands (fab fa-xxx) — keep as-is or map to generic icons
    'fa-facebook-f': 'facebook',
    'fa-twitter': 'twitter',
    'fa-instagram': 'instagram',
    'fa-linkedin-in': 'linkedin',
    'fa-youtube': 'youtube',

    // Missing mappings found in code review
    'fa-coins': 'coins',
    'fa-list-ul': 'list',
    'fa-triangle-exclamation': 'triangle-alert',
    'fa-print': 'printer',
    'fa-file-pdf': 'file-text',
    'fa-circle': 'circle',
    'fa-info-circle': 'info',
  };

  // Process a single element (convert FA → data-lucide)
  function convertElement(el) {
    var classStr = el.className || '';
    var faMatch = classStr.match(/\bfa-([a-z0-9-]+)\b/);
    if (!faMatch) return false;
    var faIcon = 'fa-' + faMatch[1];
    var lucideName = FA_TO_LUCIDE[faIcon];
    if (!lucideName) return false;
    el.setAttribute('data-lucide', lucideName);
    // Remove fa/fas/fab/far classes, keep custom classes
    el.className = classStr.replace(/\bfa[srbld]?\b/g, '').replace(/\bfa-[a-z0-9-]+\b/g, '').replace(/fa-spin/g, '').trim();
    // If it had fa-spin, add lucide-spin
    if (/\bfa-spin\b/.test(classStr)) {
      el.classList.add('lucide-spin');
    }
    return true;
  }

  // Convert all FA icons in a container and trigger Lucide
  function convertIcons(container) {
    var icons = (container || document).querySelectorAll('i[class*="fa-"]');
    var count = 0;
    for (var i = 0; i < icons.length; i++) {
      if (convertElement(icons[i])) count++;
    }
    if (count > 0 && typeof lucide !== 'undefined' && lucide.createIcons) {
      lucide.createIcons({
        attrs: { class: ['lucide-icon'] }
      });
    }
    return count;
  }

  // Expose globally
  window.LucideConverter = {
    convert: convertIcons,
    map: FA_TO_LUCIDE,
  };

  // Auto-run on DOMContentLoaded
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { convertIcons(document); });
  } else {
    convertIcons(document);
  }

  // Debounced Lucide refresh
  var refreshTimer = null;
  function debouncedRefresh() {
    if (refreshTimer) return;
    refreshTimer = setTimeout(function () {
      refreshTimer = null;
      if (typeof lucide !== 'undefined' && lucide.createIcons) {
        lucide.createIcons({ attrs: { class: ['lucide-icon'] } });
      }
    }, 50);
  }

  // Observe dynamically added content
  var observer = new MutationObserver(function (mutations) {
    var needsRefresh = false;
    for (var i = 0; i < mutations.length; i++) {
      for (var j = 0; j < mutations[i].addedNodes.length; j++) {
        var node = mutations[i].addedNodes[j];
        if (node.nodeType === 1) {
          // Convert FA icons in newly added nodes
          var icons;
          if (node.matches && node.matches('i[class*="fa-"]')) {
            icons = [node];
          } else if (node.querySelectorAll) {
            icons = node.querySelectorAll('i[class*="fa-"]');
          } else {
            icons = [];
          }
          for (var k = 0; k < icons.length; k++) {
            if (convertElement(icons[k])) needsRefresh = true;
          }
          // Also trigger Lucide refresh for data-lucide elements not yet rendered
          var lucideIcons = node.querySelectorAll
            ? node.querySelectorAll('i[data-lucide]:not(svg)')
            : (node.matches && node.matches('i[data-lucide]:not(svg)') ? [node] : []);
          if (lucideIcons.length > 0) needsRefresh = true;
        }
      }
    }
    if (needsRefresh) debouncedRefresh();
  });
  if (document.body) {
    observer.observe(document.body, { childList: true, subtree: true });
  }
})();
