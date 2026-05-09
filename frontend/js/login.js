// =======================================
// GLOBAL VARIABLES
// =======================================

let currentLang = (window.I18n && typeof window.I18n.getLanguage === 'function')
    ? window.I18n.getLanguage()
    : (localStorage.getItem('lang') || 'fr');

function updateLoginAccessibility() {
    var langToggle = document.getElementById('lang-toggle');
    var forgotBtn = document.querySelector('.forgot-link');
    if (langToggle) {
        langToggle.setAttribute('aria-label', currentLang === 'ar' ? 'التبديل إلى الفرنسية' : 'Basculer vers l\'arabe');
    }
    if (forgotBtn) {
        forgotBtn.setAttribute('aria-label', currentLang === 'ar' ? 'استعادة كلمة المرور' : 'Recuperer le mot de passe');
    }
}

// =======================================
// TOAST
// =======================================
function showToast(message, type = 'error') {
    if (window.UI && typeof window.UI.showToast === 'function') {
        window.UI.showToast(message, type);
        return;
    }
    console.warn('[login] UI.showToast unavailable:', message);
}

// =======================================
// PARTICLES BACKGROUND
// =======================================

function spawnParticles() {

    const container = document.getElementById("particles");
    if (!container) return;

    const colors = [
        "rgba(212,175,55,0.55)",
        "rgba(90,124,58,0.35)",
        "rgba(212,175,55,0.28)",
        "rgba(255,255,255,0.18)"
    ];

    const fragment = document.createDocumentFragment();

    for (let i = 0; i < 25; i++) {

        const p = document.createElement("div");

        const size = 4 + Math.random() * 9;
        const left = Math.random() * 100;
        const dur  = 8 + Math.random() * 12;

        p.className = "particle";

        p.style.width = size + "px";
        p.style.height = size + "px";
        p.style.left = left + "%";
        p.style.animationDuration = dur + "s";
        p.style.background = colors[Math.floor(Math.random() * colors.length)];

        fragment.appendChild(p);

    }

    container.appendChild(fragment);
}


// =======================================
// LANGUAGE SWITCH
// =======================================

function toggleLanguage() {
    currentLang = currentLang === "fr" ? "ar" : "fr";
    if (window.I18n && typeof window.I18n.setLanguage === 'function') {
        window.I18n.setLanguage(currentLang, { persist: true, apply: true });
        updateLoginAccessibility();
        return;
    }

    localStorage.setItem('lang', currentLang);
    document.documentElement.lang = currentLang;
    document.documentElement.dir = currentLang === "ar" ? "rtl" : "ltr";
    document.body.classList.toggle("rtl", currentLang === "ar");
    updateLoginAccessibility();
}


// =======================================
// LOGIN HANDLER
// =======================================

async function handleLogin(e) {
    e.preventDefault();
    const emailEl = document.getElementById("login-email");
    const passEl  = document.getElementById("loginPassword");
    const btn = document.getElementById("login-submit-btn");
    if (!emailEl || !passEl || !btn) return;

    if (btn.disabled) return;
    btn.disabled = true;
    btn.innerText = window.t ? window.t('signing_in') : 'signing_in';

    try {
        await Api.login(emailEl.value.trim(), passEl.value);
        showToast('✅ ' + (window.t ? window.t('login_success') : 'login_success'), 'success');
        setTimeout(() => { window.location.href = "master.html#dashboard"; }, 600);
    } catch (err) {
        let msg;
        if (err.status === 401)      msg = window.t ? window.t('login_invalid') : 'login_invalid';
        else if (err.status === 429) msg = window.t ? window.t('too_many_attempts') : 'too_many_attempts';
        else                         msg = err.message || (window.t ? window.t('generic_error') : 'generic_error');
        showToast(msg, 'error');
        btn.disabled = false;
        btn.innerText = window.t ? window.t('sign_in') : 'sign_in';
    }
}

// =======================================
// FORGOT PASSWORD
// =======================================
async function forgotPassword() {
    const email = prompt(window.t ? window.t('password_reset_prompt') : 'password_reset_prompt');
    if (!email) return;
    try {
        await Api.request('/auth/forgot-password', {
            method: 'POST',
            body: { email: email },
            auth: false,
            silent: true,
            retry: false,
        });
        showToast(
            window.t ? window.t('password_reset_sent') : 'password_reset_sent',
            'success'
        );
    } catch {}
}

// =======================================
// INIT
// =======================================
document.addEventListener("DOMContentLoaded", () => {
    if (window.I18n && typeof window.I18n.setLanguage === 'function') {
        currentLang = window.I18n.setLanguage(currentLang, { persist: true, apply: true });
    }
    updateLoginAccessibility();
    // Check cached user only (no API call) to avoid race with login form submission
    if (typeof Api !== 'undefined' && Api.isAuthenticated()) {
        window.location.href = "master.html#dashboard";
    }
    spawnParticles();
});