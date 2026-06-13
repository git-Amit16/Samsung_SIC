function initAnalyticsCharts(balanceTrends, monthlyAnalysis, typeBreakdown) {
    Chart.defaults.font.family = "'Inter', sans-serif";
    Chart.defaults.color = '#64748b';

    const balanceCtx = document.getElementById('balanceTrendChart');
    if (balanceCtx && balanceTrends.labels.length > 0) {
        new Chart(balanceCtx, {
            type: 'bar',
            data: {
                labels: balanceTrends.labels,
                datasets: [{
                    label: 'Balance (₹)',
                    data: balanceTrends.balances,
                    backgroundColor: 'rgba(30, 64, 175, 0.75)',
                    borderColor: 'rgba(30, 64, 175, 1)',
                    borderWidth: 1,
                    borderRadius: 6,
                    hoverBackgroundColor: 'rgba(30, 64, 175, 0.9)'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: (ctx) => ` ₹${ctx.raw.toLocaleString('en-IN', { minimumFractionDigits: 2 })}`
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: (value) => '₹' + value.toLocaleString('en-IN')
                        },
                        grid: { color: '#f1f5f9' }
                    },
                    x: { grid: { display: false } }
                }
            }
        });
    } else if (balanceCtx) {
        balanceCtx.parentElement.innerHTML = '<p class="text-muted text-center py-5">No account data to display.</p>';
    }

    const typeCtx = document.getElementById('typeBreakdownChart');
    if (typeCtx) {
        const total = typeBreakdown.deposit + typeBreakdown.withdraw + typeBreakdown.transfer;
        if (total > 0) {
            new Chart(typeCtx, {
                type: 'doughnut',
                data: {
                    labels: ['Deposits', 'Withdrawals', 'Transfers'],
                    datasets: [{
                        data: [typeBreakdown.deposit, typeBreakdown.withdraw, typeBreakdown.transfer],
                        backgroundColor: [
                            'rgba(5, 150, 105, 0.85)',
                            'rgba(220, 38, 38, 0.85)',
                            'rgba(2, 132, 199, 0.85)'
                        ],
                        borderWidth: 2,
                        borderColor: '#fff'
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: { position: 'bottom' }
                    }
                }
            });
        } else {
            typeCtx.parentElement.innerHTML = '<p class="text-muted text-center">No transactions yet.</p>';
        }
    }

    const monthlyCtx = document.getElementById('monthlyAnalysisChart');
    if (monthlyCtx && monthlyAnalysis.labels.length > 0) {
        new Chart(monthlyCtx, {
            type: 'line',
            data: {
                labels: monthlyAnalysis.labels,
                datasets: [
                    {
                        label: 'Deposits',
                        data: monthlyAnalysis.deposits,
                        borderColor: 'rgba(5, 150, 105, 1)',
                        backgroundColor: 'rgba(5, 150, 105, 0.1)',
                        fill: true,
                        tension: 0.3
                    },
                    {
                        label: 'Withdrawals',
                        data: monthlyAnalysis.withdrawals,
                        borderColor: 'rgba(220, 38, 38, 1)',
                        backgroundColor: 'rgba(220, 38, 38, 0.1)',
                        fill: true,
                        tension: 0.3
                    },
                    {
                        label: 'Transfers',
                        data: monthlyAnalysis.transfers,
                        borderColor: 'rgba(2, 132, 199, 1)',
                        backgroundColor: 'rgba(2, 132, 199, 0.1)',
                        fill: true,
                        tension: 0.3
                    }
                ]
            },
            options: {
                responsive: true,
                interaction: { mode: 'index', intersect: false },
                plugins: {
                    legend: { position: 'top' },
                    tooltip: {
                        callbacks: {
                            label: (ctx) => ` ${ctx.dataset.label}: ₹${ctx.raw.toLocaleString('en-IN', { minimumFractionDigits: 2 })}`
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: (value) => '₹' + value.toLocaleString('en-IN')
                        },
                        grid: { color: '#f1f5f9' }
                    },
                    x: { grid: { display: false } }
                }
            }
        });
    } else if (monthlyCtx) {
        monthlyCtx.parentElement.innerHTML = '<p class="text-muted text-center py-5">No monthly transaction data yet.</p>';
    }
}
