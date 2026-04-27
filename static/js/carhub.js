window.CarHub = {
    initDashboardCharts(url) {
        const revenueCanvas = document.getElementById('revenueChart');
        const brandCanvas = document.getElementById('brandChart');
        if (!revenueCanvas || !brandCanvas) return;

        fetch(url)
            .then((response) => response.json())
            .then((data) => {
                new Chart(revenueCanvas, {
                    type: 'line',
                    data: {
                        labels: data.revenue.labels.length ? data.revenue.labels : ['No sales'],
                        datasets: [{
                            data: data.revenue.values.length ? data.revenue.values : [0],
                            borderColor: '#0f766e',
                            backgroundColor: 'rgba(15, 118, 110, 0.12)',
                            fill: true,
                            tension: 0.35
                        }]
                    },
                    options: { maintainAspectRatio: false, plugins: { legend: { display: false } } }
                });

                new Chart(brandCanvas, {
                    type: 'doughnut',
                    data: {
                        labels: data.brands.labels.length ? data.brands.labels : ['No inventory'],
                        datasets: [{
                            data: data.brands.values.length ? data.brands.values : [1],
                            backgroundColor: ['#0f766e', '#2563eb', '#f59e0b', '#dc2626', '#7c3aed', '#0891b2']
                        }]
                    },
                    options: { maintainAspectRatio: false, plugins: { legend: { position: 'bottom' } } }
                });
            });
    }
};

document.addEventListener('DOMContentLoaded', () => {
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark') document.documentElement.classList.add('dark');

    document.querySelectorAll('[data-theme-toggle]').forEach((button) => {
        button.addEventListener('click', () => {
            document.documentElement.classList.toggle('dark');
            localStorage.setItem('theme', document.documentElement.classList.contains('dark') ? 'dark' : 'light');
        });
    });

    document.querySelectorAll('[data-mobile-menu]').forEach((button) => {
        button.addEventListener('click', () => {
            document.querySelector('[data-mobile-nav]')?.classList.toggle('hidden');
        });
    });

    document.querySelectorAll('[data-modal-open]').forEach((button) => {
        button.addEventListener('click', () => {
            document.getElementById(button.dataset.modalOpen)?.classList.add('open');
        });
    });

    document.querySelectorAll('[data-modal-close], .modal').forEach((element) => {
        element.addEventListener('click', (event) => {
            if (event.target === element || element.hasAttribute('data-modal-close')) {
                element.closest('.modal')?.classList.remove('open');
            }
        });
    });

    document.querySelectorAll('[data-confirm]').forEach((form) => {
        form.addEventListener('submit', (event) => {
            if (!confirm(form.dataset.confirm)) event.preventDefault();
        });
    });

    document.querySelectorAll('[data-ajax-form]').forEach((form) => {
        form.addEventListener('submit', async (event) => {
            event.preventDefault();
            const button = form.querySelector('[type="submit"]');
            if (button) button.disabled = true;
            try {
                const response = await fetch(form.action, {
                    method: form.method || 'POST',
                    body: new FormData(form),
                    headers: { 'X-Requested-With': 'XMLHttpRequest' }
                });
                const payload = await response.json();
                if (!response.ok || !payload.ok) throw new Error(payload.error || 'Request failed.');
                window.location.reload();
            } catch (error) {
                alert(error.message);
            } finally {
                if (button) button.disabled = false;
            }
        });
    });
});
