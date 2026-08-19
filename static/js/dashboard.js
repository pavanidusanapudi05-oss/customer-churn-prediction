/**
 * Dashboard Visualizations and KPI charts using Chart.js
 */

document.addEventListener('DOMContentLoaded', () => {
    if (typeof edaData === 'undefined' || !edaData.charts) {
        console.error('EDA data not available for charts.');
        return;
    }

    // Global Chart.js dark theme defaults
    Chart.defaults.color = '#94a3b8';
    Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.06)';
    Chart.defaults.font.family = "'Inter', sans-serif";
    Chart.defaults.font.size = 11;

    // 1. Contract Churn Rate Bar Chart
    const contractCtx = document.getElementById('contractChurnChart')?.getContext('2d');
    if (contractCtx) {
        const contractData = edaData.charts.contract;
        new Chart(contractCtx, {
            type: 'bar',
            data: {
                labels: contractData.labels,
                datasets: [{
                    label: 'Churn Rate (%)',
                    data: contractData.churn_rates,
                    backgroundColor: [
                        'rgba(244, 63, 94, 0.7)',
                        'rgba(245, 158, 11, 0.7)',
                        'rgba(16, 185, 129, 0.7)'
                    ],
                    borderColor: [
                        '#f43f5e',
                        '#f59e0b',
                        '#10b981'
                    ],
                    borderWidth: 1.5,
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: (ctx) => ` Churn Rate: ${ctx.parsed.y}%`
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: (v) => `${v}%`
                        },
                        grid: { color: 'rgba(255, 255, 255, 0.05)' }
                    },
                    x: { grid: { display: false } }
                }
            }
        });
    }

    // 2. Tenure Cohort Retention vs Churn (Grouped Bar)
    const tenureCtx = document.getElementById('tenureCohortChart')?.getContext('2d');
    if (tenureCtx) {
        const tenureData = edaData.charts.tenure_cohorts;
        new Chart(tenureCtx, {
            type: 'bar',
            data: {
                labels: tenureData.labels,
                datasets: [
                    {
                        label: 'Retained Customers',
                        data: tenureData.retained,
                        backgroundColor: 'rgba(59, 130, 246, 0.75)',
                        borderColor: '#3b82f6',
                        borderWidth: 1,
                        borderRadius: 5
                    },
                    {
                        label: 'Churned Customers',
                        data: tenureData.churned,
                        backgroundColor: 'rgba(244, 63, 94, 0.75)',
                        borderColor: '#f43f5e',
                        borderWidth: 1,
                        borderRadius: 5
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                        labels: { boxWidth: 12, padding: 12 }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: { color: 'rgba(255, 255, 255, 0.05)' }
                    },
                    x: { grid: { display: false } }
                }
            }
        });
    }

    // 3. Payment Method Churn Rate Horizontal Bar Chart
    const paymentCtx = document.getElementById('paymentMethodChart')?.getContext('2d');
    if (paymentCtx) {
        const paymentData = edaData.charts.payment_method;
        new Chart(paymentCtx, {
            type: 'bar',
            data: {
                labels: paymentData.labels,
                datasets: [{
                    label: 'Churn Rate (%)',
                    data: paymentData.churn_rates,
                    backgroundColor: paymentData.churn_rates.map(rate => 
                        rate > 40 ? 'rgba(244, 63, 94, 0.75)' :
                        rate > 25 ? 'rgba(245, 158, 11, 0.75)' : 'rgba(16, 185, 129, 0.75)'
                    ),
                    borderColor: paymentData.churn_rates.map(rate => 
                        rate > 40 ? '#f43f5e' :
                        rate > 25 ? '#f59e0b' : '#10b981'
                    ),
                    borderWidth: 1.5,
                    borderRadius: 6
                }]
            },
            options: {
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: (ctx) => ` Churn Rate: ${ctx.parsed.x}%`
                        }
                    }
                },
                scales: {
                    x: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: (v) => `${v}%`
                        },
                        grid: { color: 'rgba(255, 255, 255, 0.05)' }
                    },
                    y: { grid: { display: false } }
                }
            }
        });
    }

    // 4. Internet Service Churn Rate Chart
    const internetCtx = document.getElementById('internetServiceChart')?.getContext('2d');
    if (internetCtx) {
        const internetData = edaData.charts.internet_service;
        new Chart(internetCtx, {
            type: 'bar',
            data: {
                labels: internetData.labels,
                datasets: [{
                    label: 'Churn Rate (%)',
                    data: internetData.churn_rates,
                    backgroundColor: [
                        'rgba(99, 102, 241, 0.75)',
                        'rgba(244, 63, 94, 0.75)',
                        'rgba(16, 185, 129, 0.75)'
                    ],
                    borderColor: [
                        '#6366f1',
                        '#f43f5e',
                        '#10b981'
                    ],
                    borderWidth: 1.5,
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: (ctx) => ` Churn Rate: ${ctx.parsed.y}%`
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: (v) => `${v}%`
                        },
                        grid: { color: 'rgba(255, 255, 255, 0.05)' }
                    },
                    x: { grid: { display: false } }
                }
            }
        });
    }
});
