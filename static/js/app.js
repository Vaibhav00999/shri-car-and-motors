function appShell() {
    return {
        sidebarOpen: false,
        loading: true,
        darkMode: localStorage.getItem('darkMode') === 'true',
        toggleDarkMode() {
            this.darkMode = !this.darkMode;
            localStorage.setItem('darkMode', this.darkMode);
        },
        init() {
            document.documentElement.classList.toggle('dark', this.darkMode);
            setTimeout(() => {
                this.loading = false;
            }, 450);
            this.$watch('darkMode', (value) => {
                document.documentElement.classList.toggle('dark', value);
            });
        }
    };
}

function modalManager() {
    return {
        currentModal: null,
        open(id) { this.currentModal = id; },
        close() { this.currentModal = null; },
        isOpen(id) { return this.currentModal === id; }
    };
}

function imagePreview(initialUrl = '') {
    return {
        previewUrl: initialUrl,
        updatePreview(event) {
            const file = event.target.files[0];
            this.previewUrl = file ? URL.createObjectURL(file) : initialUrl;
        }
    };
}

function confirmDelete(message) {
    return window.confirm(message);
}

function syncCarView() {
    const currentView = localStorage.getItem('carView') || 'grid';
    const grid = document.getElementById('carGridView');
    const table = document.getElementById('carTableView');
    if (!grid || !table) return;
    if (currentView === 'table') {
        grid.classList.add('hidden');
        table.classList.remove('hidden');
    } else {
        table.classList.add('hidden');
        grid.classList.remove('hidden');
    }
}

function initCustomerLiveFilter() {
    const input = document.getElementById('customerLiveSearch');
    const rows = document.querySelectorAll('[data-customer-row]');
    if (!input || !rows.length) return;
    input.addEventListener('input', () => {
        const query = input.value.trim().toLowerCase();
        rows.forEach((row) => {
            row.style.display = row.textContent.toLowerCase().includes(query) ? '' : 'none';
        });
    });
}

function initModalFallbacks() {
    const modalState = { current: null };

    const syncFallbackModals = () => {
        document.querySelectorAll('[x-show]').forEach((element) => {
            const expression = element.getAttribute('x-show') || '';
            const match = expression.match(/isOpen\('([^']+)'\)/);
            if (!match) return;
            const modalId = match[1];
            element.style.display = modalState.current === modalId ? 'flex' : 'none';
        });
    };

    document.querySelectorAll('[data-open-modal]').forEach((button) => {
        button.addEventListener('click', (event) => {
            event.preventDefault();
            modalState.current = button.getAttribute('data-open-modal');
            syncFallbackModals();
        });
    });

    document.querySelectorAll('[data-close-modal]').forEach((button) => {
        button.addEventListener('click', (event) => {
            event.preventDefault();
            modalState.current = null;
            syncFallbackModals();
        });
    });

    const openModalFromUrl = () => {
        const params = new URLSearchParams(window.location.search);
        const modalName = params.get('openModal');
        if (!modalName) return;
        modalState.current = modalName;
        syncFallbackModals();
    };

    document.querySelectorAll('[x-show]').forEach((overlay) => {
        overlay.addEventListener('click', (event) => {
            if (event.target === overlay) {
                modalState.current = null;
                syncFallbackModals();
            }
        });
    });

    syncFallbackModals();
    openModalFromUrl();
}

async function initDashboardCharts(url) {
    const salesCanvas = document.getElementById('salesChart');
    const brandCanvas = document.getElementById('brandChart');
    if (!salesCanvas || !brandCanvas) return;

    const response = await fetch(url);
    const payload = await response.json();
    const monthLabels = payload.sales.labels.map((month) => new Date(2026, month - 1, 1).toLocaleString('en', { month: 'short' }));

    new Chart(salesCanvas, {
        type: 'line',
        data: {
            labels: monthLabels,
            datasets: [{
                label: 'Revenue',
                data: payload.sales.values,
                borderColor: '#0f6cbd',
                backgroundColor: 'rgba(15, 108, 189, 0.16)',
                fill: true,
                tension: 0.35
            }]
        },
        options: { maintainAspectRatio: false, plugins: { legend: { display: false } } }
    });

    new Chart(brandCanvas, {
        type: 'doughnut',
        data: {
            labels: payload.brands.labels,
            datasets: [{ data: payload.brands.values, backgroundColor: ['#0f6cbd', '#06b6d4', '#f97316', '#14b8a6', '#f59e0b', '#1d4ed8'] }]
        },
        options: { maintainAspectRatio: false, plugins: { legend: { position: 'bottom' } } }
    });
}

document.addEventListener('DOMContentLoaded', initCustomerLiveFilter);
document.addEventListener('DOMContentLoaded', initModalFallbacks);
