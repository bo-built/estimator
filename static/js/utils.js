function getCookie(name) {
    // Fetch and return a cookie from the document of given name
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function validNumber(val) {
    return val !== null &&
        String(val).trim() !== "" &&
        Number.isFinite(Number(val)) &&
        Number(val) > 0
}

function getNextParam() {
    // Search the URL for a "next" query param
    // If it exusts and if it is safely formatted, return it
    const urlParams = new URLSearchParams(window.location.search);
    const nextUrl = urlParams.get('next');

    const isSafeNext = nextUrl && nextUrl.startsWith('/') && !nextUrl.startsWith('//');

    if (isSafeNext) {
        return nextUrl;
    }
    return false;
}

function showLoadedData() {
    /*
        Relies on an element with ID "loading-placeholder"
        and one with ID ""
    */
    document.getElementById('loading-placeholder').classList.add('hidden');
    document.getElementById('loaded-data').classList.remove('hidden');
}

function clone(obj) {
    return JSON.parse(JSON.stringify(obj));
}

function formatCurrency(value) {
    const num = parseFloat(value);
    if (isNaN(num)) return '$0.00';

    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
    }).format(num);
}

function capitalize(word) {
    if (!word) return '';
    return word.charAt(0).toUpperCase() + word.slice(1).toLowerCase();
}

function comparativeClass(should_be_bigger, should_be_smaller) {
    if (should_be_bigger >= should_be_smaller) {
        return 'data-point_positive';
    } else {
        return 'data-point_negative';
    }
}

function onTargetClass(relevant_percent) {
    absolute_value = Math.abs(relevant_percent);
    if (absolute_value >= 35) {
        return 'variant_danger';
    }
    if (absolute_value >= 16) {
        return 'variant_warning';
    }
    if (absolute_value < 16) {
        return 'variant_success';
    }
    return '';
}