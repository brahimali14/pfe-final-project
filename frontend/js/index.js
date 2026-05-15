// =======================================
// GLOBAL VARIABLES
// =======================================

let currentLang = (window.I18n && typeof window.I18n.getLanguage === 'function')
    ? window.I18n.getLanguage()
    : (localStorage.getItem('lang') || 'fr');
let chatOpen = false;
let bubbleHidden = false;

function updateAccessibilityLabels() {
    var langToggle = document.getElementById('lang-toggle');
    var loginBtn = document.getElementById('login-btn');
    var chatToggle = document.getElementById('chatToggle');
    var chatClose = document.querySelector('.chat-close');
    var chatSend = document.querySelector('.chat-send');
    var chatInput = document.getElementById('chatInput');

    if (langToggle) {
        langToggle.setAttribute('aria-label', currentLang === 'ar' ? 'التبديل إلى الفرنسية' : 'Basculer vers l\'arabe');
    }
    if (loginBtn) {
        loginBtn.setAttribute('aria-label', hasValidAccessToken()
            ? (currentLang === 'ar' ? 'الذهاب إلى لوحة التحكم' : 'Acceder au tableau de bord')
            : (currentLang === 'ar' ? 'الذهاب إلى صفحة تسجيل الدخول' : 'Acceder a la page de connexion'));
    }
    if (chatToggle) {
        chatToggle.setAttribute('aria-expanded', chatOpen ? 'true' : 'false');
        chatToggle.setAttribute('aria-label', chatOpen
            ? (currentLang === 'ar' ? 'إغلاق المساعد' : 'Fermer l\'assistant')
            : (currentLang === 'ar' ? 'فتح المساعد' : 'Ouvrir l\'assistant'));
    }
    if (chatClose) {
        chatClose.setAttribute('aria-label', currentLang === 'ar' ? 'إغلاق المساعد' : 'Fermer l\'assistant');
    }
    if (chatSend) {
        chatSend.setAttribute('aria-label', currentLang === 'ar' ? 'إرسال الرسالة' : 'Envoyer le message');
    }
    if (chatInput) {
        chatInput.setAttribute('aria-label', currentLang === 'ar' ? 'اكتب رسالتك' : 'Saisissez votre message');
    }
}

function hasValidAccessToken() {
    if (!window.Api || typeof Api.getCachedUser !== 'function') return false;
    return !!Api.getCachedUser();
}

function syncLoginButtonState() {
    var loginBtn = document.getElementById('login-btn');
    if (!loginBtn) return;

    var label = loginBtn.querySelector('.lang-text');
    var icon = loginBtn.querySelector('i');
    if (hasValidAccessToken()) {
        loginBtn.href = 'master.html#dashboard';
        if (icon) { icon.className = ''; icon.setAttribute('data-lucide', 'chart-line'); }
        if (label) {
            label.dataset.i18n = 'dashboard';
            label.textContent = window.t ? window.t('dashboard') : (currentLang === 'ar' ? 'لوحة التحكم' : 'Dashboard');
        }
    } else {
        loginBtn.href = 'login.html';
        if (icon) { icon.className = ''; icon.setAttribute('data-lucide', 'user'); }
        if (label) {
            label.dataset.i18n = 'login';
            label.textContent = window.t ? window.t('login') : (currentLang === 'ar' ? 'تسجيل الدخول' : 'Connexion');
        }
    }
}


// =======================================
// PAGE LOAD
// =======================================

window.addEventListener("load", () => {

    setTimeout(() => {

        const loading = document.getElementById("loadingScreen");

        if (loading) loading.classList.add("hidden");

    }, 1200);

});


// =======================================
// PUBLIC LEAFLET MAP
// =======================================
function initPublicMap() {
    var container = document.getElementById('public-leaflet-map');
    if (!container || typeof L === 'undefined') return;

    var map = L.map('public-leaflet-map', { scrollWheelZoom: false })
               .setView([28.0339, 1.6596], 5);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© <a href="https://www.openstreetmap.org/">OpenStreetMap</a>',
        maxZoom: 18
    }).addTo(map);

    // Try to load wilayas boundaries from public API
    var geojsonPromise = window.Api && typeof Api.request === 'function'
        ? Api.request('/wilayas/geojson', { method: 'GET', auth: false, silent: true })
        : Promise.resolve(null);

    geojsonPromise
        .then(function(geojson){
            if (!geojson || !geojson.features) return;
            L.geoJSON(geojson, {
                style: {
                    color: '#1C4B2D', weight: 1.5,
                    fillColor: '#D4AF37', fillOpacity: 0.08
                },
                onEachFeature: function(feat, layer){
                    var n = feat.properties && (feat.properties.nom_ar || feat.properties.nom || '');
                    if (n) layer.bindTooltip(n);
                }
            }).addTo(map);
        })
        .catch(function(){
            var notice = document.createElement('div');
            notice.className = 'public-map-notice';
            notice.textContent = window.t ? window.t('map_temp_unavailable') : 'map_temp_unavailable';
            container.appendChild(notice);
        });
}

document.addEventListener('DOMContentLoaded', initPublicMap);
document.addEventListener('DOMContentLoaded', syncLoginButtonState);
document.addEventListener('DOMContentLoaded', function () {
    if (window.I18n && typeof window.I18n.setLanguage === 'function') {
        currentLang = window.I18n.setLanguage(currentLang, { persist: true, apply: true });
        syncLoginButtonState();
    }
    updateAccessibilityLabels();
});


// =======================================
// LANGUAGE TOGGLE
// =======================================

function toggleLanguage() {

    currentLang = currentLang === "fr" ? "ar" : "fr";

    if (window.I18n && typeof window.I18n.setLanguage === 'function') {
        window.I18n.setLanguage(currentLang, { persist: true, apply: true });
        syncLoginButtonState();
        updateAccessibilityLabels();
        return;
    }

    localStorage.setItem('lang', currentLang);

    document.documentElement.lang = currentLang;
    document.documentElement.dir = currentLang === "ar" ? "rtl" : "ltr";

    document.body.classList.toggle("rtl", currentLang === "ar");

    document.querySelectorAll(".lang-text").forEach(el => {

        const txt = el.dataset[currentLang];

        if (txt) el.textContent = txt;

    });

    updateAccessibilityLabels();

}


// =======================================
// CHAT SYSTEM
// =======================================

function toggleChat() {

    chatOpen = !chatOpen;

    const win = document.getElementById("chatWindow");
    const btn = document.getElementById("chatToggle");

    if (!win) return;

    win.classList.toggle("open");

    if (btn) {
        const icon = btn.querySelector('i');
        if (icon) {
            icon.className = '';
            icon.setAttribute('data-lucide', chatOpen ? 'x' : 'message-circle');
        }
    }

    updateAccessibilityLabels();

}


function sendChat() {

    const input = document.getElementById("chatInput");

    if (!input) return;

    const text = input.value.trim();

    if (!text) return;

    const messages = document.getElementById("chatMessages");

    const userMsg = document.createElement("div");

    userMsg.className = "chat-msg user";

    userMsg.textContent = text;

    messages.appendChild(userMsg);

    input.value = "";

    messages.scrollTop = messages.scrollHeight;

    setTimeout(() => {

        const bot = document.createElement("div");

        bot.className = "chat-msg bot";

        bot.textContent =
            currentLang === "fr"
                ? "Merci pour votre message."
                : "شكراً لرسالتك.";

        messages.appendChild(bot);

        messages.scrollTop = messages.scrollHeight;

    }, 900);

}


// =======================================
// SMOOTH SCROLL
// =======================================

document.addEventListener("click", e => {

    const link = e.target.closest('a[href^="#"]');

    if (!link) return;

    const target = document.querySelector(link.getAttribute("href"));

    if (target) {

        e.preventDefault();

        target.scrollIntoView({
            behavior: "smooth"
        });

    }

});

// =======================================
// CARD 3D EFFECT
// =======================================

function debounceMouseMove(handler, delay = 16) {
    let timeout;
    return function (e) {
        clearTimeout(timeout);
        timeout = setTimeout(() => handler.call(this, e), delay);
    };
}

document.addEventListener("mousemove", e => {

    const card = e.target.closest(".feature-card");

    if (!card) return;

    const rect = card.getBoundingClientRect();

    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    const rotateX = (y - rect.height / 2) / 20;
    const rotateY = (rect.width / 2 - x) / 20;

    card.style.transform =
        `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale(1.05)`;

});


// =======================================
// PARALLAXE OPTIMISÉ
let ticking = false;
let lastY = 0;
const layer1 = document.getElementById("layer1");
const layer2 = document.getElementById("layer2");
window.addEventListener("scroll", () => {
    lastY = window.scrollY;
    if (!ticking) {
        window.requestAnimationFrame(() => {
            if (layer1) layer1.style.transform = `translateY(${lastY * 0.3}px)`;
            if (layer2) layer2.style.transform = `translateY(${lastY * 0.5}px)`;
            ticking = false;
        });
        ticking = true;
    }
});

// =======================================
// STATS ANIMATION
// =======================================

function animateValue(el, start, end, duration) {

    let startTime = null;

    function animate(time) {

        if (!startTime) startTime = time;

        const progress = Math.min((time - startTime) / duration, 1);

        el.textContent = Math.floor(progress * (end - start) + start).toLocaleString();

        if (progress < 1) requestAnimationFrame(animate);

    }

    requestAnimationFrame(animate);

}


const observer = new IntersectionObserver(entries => {

    entries.forEach(entry => {

        if (entry.isIntersecting) {

            entry.target.querySelectorAll(".stat-number").forEach(stat => {

                const val = parseInt(stat.dataset.value || "0");

                animateValue(stat, 0, val, 1500);

            });

            observer.unobserve(entry.target);

        }

    });

}, { threshold: 0.3 });


document.querySelectorAll(".stats").forEach(s => observer.observe(s));


// =======================================
// PARTICLE EFFECT (LIMITED)
// =======================================

let particleInterval;
const maxParticles = 15;
function startParticles() {
    particleInterval = setInterval(() => {
        const currentParticles = document.querySelectorAll('.particle').length;
        if (currentParticles < maxParticles) {
            createParticle();
        }
    }, 800);
}
window.addEventListener('load', startParticles);
window.addEventListener('beforeunload', () => clearInterval(particleInterval));
function createParticle() {
    const p = document.createElement("div");
    p.className = "particle";
    p.style.left = Math.random() * window.innerWidth + "px";
    p.style.top = window.innerHeight + "px";
    p.style.animation = "riseUp 2s linear forwards";
    p.style.pointerEvents = "none";
    document.body.appendChild(p);
    setTimeout(() => p.remove(), 2000);
}


// =======================================
// BACKGROUND MODE
// =======================================

function updateBackground() {

    const hour = new Date().getHours();

    const root = document.documentElement;

    if (hour >= 6 && hour < 18) {

        root.style.setProperty("--cream", "#FAF7F0");

    } else {

        root.style.setProperty("--cream", "#1A2A1A");

        document.body.style.color = "#eee";

    }

}

updateBackground();


// =======================================
// IMAGE PRELOAD
// =======================================

// preloadImages supprimé (inutile)

console.log("🌱 Portail Agricole chargé.");