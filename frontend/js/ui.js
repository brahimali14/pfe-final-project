(function () {
    function TT(key) {
        return window.t ? window.t(key) : key;
    }

    function showToast(message, type) {
        var toastType = type || 'info';
        var old = document.getElementById('_global_toast');
        if (old) old.remove();

        var node = document.createElement('div');
        node.id = '_global_toast';
        node.className = 'app-toast app-toast-' + toastType;
        node.textContent = message || TT('operation_success');
        document.body.appendChild(node);

        setTimeout(function () {
            node.style.opacity = '0';
            node.style.transition = 'opacity .35s';
            setTimeout(function () {
                if (node.parentNode) node.parentNode.removeChild(node);
            }, 350);
        }, 3800);
    }

    function showError(message) {
        showToast(message || TT('generic_error'), 'error');
    }

    function showSuccess(message) {
        showToast(message || TT('operation_success'), 'success');
    }

    window.UI = {
        showToast: showToast,
        showError: showError,
        showSuccess: showSuccess
    };

    window.showToast = showToast;
})();