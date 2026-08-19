/**
 * Single Customer Prediction and Presets Handler
 */

const PRESETS = {
    high_risk: {
        gender: "Female",
        SeniorCitizen: "0",
        Partner: "No",
        Dependents: "No",
        PhoneService: "Yes",
        MultipleLines: "No",
        InternetService: "Fiber optic",
        OnlineSecurity: "No",
        OnlineBackup: "No",
        DeviceProtection: "No",
        TechSupport: "No",
        StreamingTV: "Yes",
        StreamingMovies: "Yes",
        tenure: "2",
        Contract: "Month-to-month",
        PaperlessBilling: "Yes",
        PaymentMethod: "Electronic check",
        MonthlyCharges: "94.80",
        TotalCharges: "189.60"
    },
    medium_risk: {
        gender: "Male",
        SeniorCitizen: "1",
        Partner: "Yes",
        Dependents: "No",
        PhoneService: "Yes",
        MultipleLines: "Yes",
        InternetService: "DSL",
        OnlineSecurity: "No",
        OnlineBackup: "Yes",
        DeviceProtection: "No",
        TechSupport: "No",
        StreamingTV: "No",
        StreamingMovies: "No",
        tenure: "14",
        Contract: "Month-to-month",
        PaperlessBilling: "Yes",
        PaymentMethod: "Mailed check",
        MonthlyCharges: "62.40",
        TotalCharges: "873.60"
    },
    loyal_customer: {
        gender: "Male",
        SeniorCitizen: "0",
        Partner: "Yes",
        Dependents: "Yes",
        PhoneService: "Yes",
        MultipleLines: "Yes",
        InternetService: "DSL",
        OnlineSecurity: "Yes",
        OnlineBackup: "Yes",
        DeviceProtection: "Yes",
        TechSupport: "Yes",
        StreamingTV: "Yes",
        StreamingMovies: "Yes",
        tenure: "58",
        Contract: "Two year",
        PaperlessBilling: "No",
        PaymentMethod: "Bank transfer (automatic)",
        MonthlyCharges: "78.20",
        TotalCharges: "4535.60"
    }
};

let lastPredictionData = null;

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('prediction-form');
    const tenureSlider = document.getElementById('tenure-slider');
    const tenureDisplay = document.getElementById('tenure-val-display');
    const monthlyInput = document.getElementById('monthly-charges-input');
    const totalInput = document.getElementById('total-charges-input');

    // Sync tenure slider
    if (tenureSlider && tenureDisplay) {
        tenureSlider.addEventListener('input', (e) => {
            const val = e.target.value;
            tenureDisplay.textContent = `${val} Months`;
            // Auto update total charges estimate
            if (monthlyInput && totalInput) {
                const monthly = parseFloat(monthlyInput.value) || 0;
                totalInput.value = (monthly * parseInt(val)).toFixed(2);
            }
        });
    }

    // Auto calculate TotalCharges when MonthlyCharges changes
    if (monthlyInput && totalInput && tenureSlider) {
        monthlyInput.addEventListener('input', () => {
            const monthly = parseFloat(monthlyInput.value) || 0;
            const tenure = parseInt(tenureSlider.value) || 1;
            totalInput.value = (monthly * tenure).toFixed(2);
        });
    }

    // Form submission
    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            await executePrediction();
        });
    }

    // Transfer to simulator button
    const transferBtn = document.getElementById('transfer-to-sim-btn');
    if (transferBtn) {
        transferBtn.addEventListener('click', () => {
            if (lastPredictionData) {
                sessionStorage.setItem('simulator_customer', JSON.stringify(lastPredictionData));
                window.location.href = '/simulator';
            }
        });
    }
});

function loadPreset(presetKey) {
    const data = PRESETS[presetKey];
    if (!data) return;

    const form = document.getElementById('prediction-form');
    if (!form) return;

    for (const [key, value] of Object.entries(data)) {
        const input = form.elements[key];
        if (input) {
            input.value = value;
        }
    }

    // Update tenure display
    const tenureDisplay = document.getElementById('tenure-val-display');
    if (tenureDisplay) {
        tenureDisplay.textContent = `${data.tenure} Months`;
    }

    // Auto submit to show prediction instantly
    executePrediction();
}

function resetForm() {
    const form = document.getElementById('prediction-form');
    if (form) form.reset();
    
    document.getElementById('tenure-val-display').textContent = '6 Months';
    document.getElementById('predict-result').classList.add('hidden');
    document.getElementById('predict-placeholder').classList.remove('hidden');
}

async function executePrediction() {
    const form = document.getElementById('prediction-form');
    const loadingElem = document.getElementById('predict-loading');
    const resultElem = document.getElementById('predict-result');
    const placeholderElem = document.getElementById('predict-placeholder');

    const formData = new FormData(form);
    const payload = {};
    formData.forEach((value, key) => {
        payload[key] = value;
    });

    placeholderElem.classList.add('hidden');
    resultElem.classList.add('hidden');
    loadingElem.classList.remove('hidden');

    try {
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const resData = await response.json();
        loadingElem.classList.add('hidden');

        if (!resData.success) {
            alert('Error running prediction: ' + (resData.error || 'Unknown error'));
            placeholderElem.classList.remove('hidden');
            return;
        }

        const data = resData.data;
        lastPredictionData = data.customer_profile;
        renderPredictionResult(data);

    } catch (err) {
        loadingElem.classList.add('hidden');
        placeholderElem.classList.remove('hidden');
        alert('Network or server error: ' + err.message);
    }
}

function renderPredictionResult(data) {
    const resultElem = document.getElementById('predict-result');
    const verdictText = document.getElementById('verdict-text');
    const riskBadge = document.getElementById('risk-badge');
    const gaugeProbVal = document.getElementById('gauge-prob-val');
    const gaugeCircle = document.getElementById('gauge-circle-elem');
    const barChurnVal = document.getElementById('bar-churn-val');
    const barRetainVal = document.getElementById('bar-retain-val');
    const barChurnFill = document.getElementById('bar-churn-fill');
    const barRetainFill = document.getElementById('bar-retain-fill');
    const riskFactorsList = document.getElementById('risk-factors-list');
    const retentionRecsList = document.getElementById('retention-recs-list');
    const borderCard = document.getElementById('risk-card-border');

    // Verdict text & styles
    verdictText.textContent = data.churn_prediction;
    
    // Risk Level Badge styling
    let badgeBg = 'bg-rose-500/20 text-rose-300 border border-rose-500/30';
    let gaugeColor = '#f43f5e';
    
    if (data.risk_level === 'Low') {
        badgeBg = 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30';
        gaugeColor = '#10b981';
        verdictText.className = 'text-2xl font-extrabold text-emerald-400 tracking-tight';
    } else if (data.risk_level === 'Medium') {
        badgeBg = 'bg-amber-500/20 text-amber-300 border border-amber-500/30';
        gaugeColor = '#f59e0b';
        verdictText.className = 'text-2xl font-extrabold text-amber-400 tracking-tight';
    } else if (data.risk_level === 'High') {
        badgeBg = 'bg-orange-500/20 text-orange-300 border border-orange-500/30';
        gaugeColor = '#f97316';
        verdictText.className = 'text-2xl font-extrabold text-orange-400 tracking-tight';
    } else {
        verdictText.className = 'text-2xl font-extrabold text-rose-400 tracking-tight';
    }

    riskBadge.className = `px-3 py-1 rounded-full text-xs font-bold flex items-center gap-1.5 ${badgeBg}`;
    riskBadge.innerHTML = `<span class="w-1.5 h-1.5 rounded-full" style="background-color: ${gaugeColor}"></span> Risk Tier: ${data.risk_level.toUpperCase()}`;

    // Gauge circle animation (circumference = 2 * PI * 32 ~= 201.06)
    const circumference = 201.06;
    const offset = circumference - (data.churn_probability / 100) * circumference;
    gaugeCircle.style.stroke = gaugeColor;
    gaugeCircle.style.strokeDashoffset = offset;
    gaugeProbVal.textContent = `${data.churn_probability}%`;

    // Probability Bars
    barChurnVal.textContent = `${data.churn_probability}%`;
    barRetainVal.textContent = `${data.retention_probability}%`;
    barChurnFill.style.width = `${data.churn_probability}%`;
    barRetainFill.style.width = `${data.retention_probability}%`;

    // Render Risk Factors
    riskFactorsList.innerHTML = '';
    if (data.risk_factors && data.risk_factors.length > 0) {
        data.risk_factors.forEach(item => {
            const isPos = item.type === 'positive';
            const itemDiv = document.createElement('div');
            itemDiv.className = `p-2.5 rounded-lg border flex items-start gap-2.5 ${isPos ? 'bg-emerald-950/20 border-emerald-500/20' : 'bg-rose-950/20 border-rose-500/20'}`;
            itemDiv.innerHTML = `
                <div class="mt-0.5 shrink-0 ${isPos ? 'text-emerald-400' : 'text-rose-400'}">
                    <i data-lucide="${isPos ? 'shield-check' : 'alert-circle'}" class="w-3.5 h-3.5"></i>
                </div>
                <div class="flex-1 min-w-0">
                    <div class="flex items-center justify-between gap-2">
                        <span class="font-semibold text-white text-[11px]">${item.factor}</span>
                        <span class="text-[10px] font-mono px-1.5 py-0.2 rounded ${isPos ? 'bg-emerald-500/20 text-emerald-300' : 'bg-rose-500/20 text-rose-300'}">${item.impact}</span>
                    </div>
                    <p class="text-[10px] text-slate-400 mt-0.5">${item.description}</p>
                </div>
            `;
            riskFactorsList.appendChild(itemDiv);
        });
    } else {
        riskFactorsList.innerHTML = '<p class="text-xs text-slate-400">No outlier risk flags detected.</p>';
    }

    // Render Retention Recommendations
    retentionRecsList.innerHTML = '';
    if (data.retention_recommendations && data.retention_recommendations.length > 0) {
        data.retention_recommendations.forEach(rec => {
            const recDiv = document.createElement('div');
            recDiv.className = 'p-2.5 rounded-lg bg-slate-900/80 border border-emerald-500/20 space-y-1';
            recDiv.innerHTML = `
                <div class="flex items-center justify-between">
                    <span class="font-bold text-white text-xs flex items-center gap-1.5">
                        <span class="w-1.5 h-1.5 rounded-full bg-emerald-400"></span> ${rec.action}
                    </span>
                    <span class="text-[10px] font-mono bg-emerald-500/20 text-emerald-300 px-1.5 py-0.5 rounded border border-emerald-500/30">${rec.priority}</span>
                </div>
                <p class="text-[11px] text-slate-300">${rec.strategy}</p>
                <div class="text-[10px] text-emerald-400 font-medium">Impact: ${rec.potential_risk_reduction}</div>
            `;
            retentionRecsList.appendChild(recDiv);
        });
    }

    resultElem.classList.remove('hidden');
    lucide.createIcons();
}
