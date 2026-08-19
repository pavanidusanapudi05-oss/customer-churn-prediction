/**
 * Multi-Model Benchmarks, ROC Curves and Feature Importance Charts
 */

document.addEventListener('DOMContentLoaded', () => {
    if (typeof modelsData === 'undefined' || !modelsData.all_models) {
        console.error('Model metrics data not available.');
        return;
    }

    Chart.defaults.color = '#94a3b8';
    Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.06)';
    Chart.defaults.font.family = "'Inter', sans-serif";
    Chart.defaults.font.size = 11;

    // 1. Multi-Model ROC Curves
    const rocCtx = document.getElementById('rocCurvesChart')?.getContext('2d');
    if (rocCtx) {
        const colorPalette = {
            'Logistic Regression': '#6366f1',
            'Gradient Boosting': '#10b981',
            'Random Forest': '#f59e0b',
            'Extra Trees': '#ec4899',
            'AdaBoost': '#06b6d4'
        };

        const datasets = [];

        for (const [name, model] of Object.entries(modelsData.all_models)) {
            if (model.roc_curve && model.roc_curve.length > 0) {
                const color = colorPalette[name] || '#a855f7';
                const dataPoints = model.roc_curve.map(pt => ({ x: pt.fpr, y: pt.tpr }));
                
                datasets.push({
                    label: `${name} (AUC: ${model.roc_auc}%)`,
                    data: dataPoints,
                    borderColor: color,
                    backgroundColor: 'transparent',
                    borderWidth: name === modelsData.best_model_name ? 2.5 : 1.5,
                    tension: 0.2,
                    pointRadius: 0,
                    pointHoverRadius: 4
                });
            }
        }

        // Add 45-degree diagonal reference line
        datasets.push({
            label: 'Random Guess (AUC: 50.0%)',
            data: [{ x: 0, y: 0 }, { x: 1, y: 1 }],
            borderColor: 'rgba(255, 255, 255, 0.2)',
            borderDash: [5, 5],
            borderWidth: 1,
            pointRadius: 0,
            fill: false
        });

        new Chart(rocCtx, {
            type: 'line',
            data: { datasets },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                        labels: { boxWidth: 10, padding: 8, font: { size: 10 } }
                    },
                    tooltip: {
                        callbacks: {
                            label: (ctx) => ` ${ctx.dataset.label}: FPR=${ctx.parsed.x.toFixed(3)}, TPR=${ctx.parsed.y.toFixed(3)}`
                        }
                    }
                },
                scales: {
                    x: {
                        type: 'linear',
                        min: 0,
                        max: 1,
                        title: { display: true, text: 'False Positive Rate (FPR)', color: '#64748b' },
                        grid: { color: 'rgba(255, 255, 255, 0.05)' }
                    },
                    y: {
                        min: 0,
                        max: 1,
                        title: { display: true, text: 'True Positive Rate (TPR)', color: '#64748b' },
                        grid: { color: 'rgba(255, 255, 255, 0.05)' }
                    }
                }
            }
        });
    }

    // 2. Global Feature Importance Horizontal Bar Chart
    const featCtx = document.getElementById('featureImportanceChart')?.getContext('2d');
    if (featCtx && typeof featureImportanceData !== 'undefined' && featureImportanceData.length > 0) {
        // Take top 10 features and reverse for ascending layout
        const topFeats = featureImportanceData.slice(0, 10).reverse();
        const labels = topFeats.map(f => f.feature);
        const values = topFeats.map(f => f.importance);

        new Chart(featCtx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Relative Weight / Importance',
                    data: values,
                    backgroundColor: 'rgba(99, 102, 241, 0.8)',
                    borderColor: '#6366f1',
                    borderWidth: 1,
                    borderRadius: 4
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
                            label: (ctx) => ` Relative Importance: ${ctx.parsed.x.toFixed(4)}`
                        }
                    }
                },
                scales: {
                    x: {
                        beginAtZero: true,
                        grid: { color: 'rgba(255, 255, 255, 0.05)' }
                    },
                    y: {
                        grid: { display: false }
                    }
                }
            }
        });
    }
});
