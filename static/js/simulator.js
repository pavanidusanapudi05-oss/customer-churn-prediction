/**
 * Interactive What-If Scenario Retention Simulator
 */

let simulationDebounceTimer = null;

document.addEventListener('DOMContentLoaded', () => {
    // Check if customer was transferred from single predictor
    const savedCustomerJson = sessionStorage.getItem('simulator_customer');
    if (savedCustomerJson) {
        try {
            const savedCust = JSON.parse(savedCustomerJson);
            populateBaselineFromSaved(savedCust);
        } catch (e) {
            console.error('Error parsing saved customer profile:', e);
        }
    }

    // Set up change listeners on all input fields
    const inputsToWatch = [
        'base-contract', 'base-tenure', 'base-techsupport', 'base-security',
        'base-payment', 'base-monthly', 'sim-contract', 'sim-techsupport',
        'sim-security', 'sim-payment', 'sim-discount-slider'
    ];

    inputsToWatch.forEach(id => {
        const el = document.getElementById(id);
        if (el) {
            el.addEventListener('input', scheduleSimulation);
            el.addEventListener('change', scheduleSimulation);
        }
    });

    // Discount slider display
    const discountSlider = document.getElementById('sim-discount-slider');
    const discountDisplay = document.getElementById('discount-display');
    if (discountSlider && discountDisplay) {
        discountSlider.addEventListener('input', (e) => {
            discountDisplay.textContent = `${e.target.value}% Off`;
        });
    }

    // Run initial simulation
    runSimulation();
});

function populateBaselineFromSaved(cust) {
    if (cust.Contract) document.getElementById('base-contract').value = cust.Contract;
    if (cust.tenure) document.getElementById('base-tenure').value = cust.tenure;
    if (cust.TechSupport) document.getElementById('base-techsupport').value = cust.TechSupport;
    if (cust.OnlineSecurity) document.getElementById('base-security').value = cust.OnlineSecurity;
    if (cust.PaymentMethod) document.getElementById('base-payment').value = cust.PaymentMethod;
    if (cust.MonthlyCharges) document.getElementById('base-monthly').value = cust.MonthlyCharges;
}

function scheduleSimulation() {
    clearTimeout(simulationDebounceTimer);
    simulationDebounceTimer = setTimeout(runSimulation, 150);
}

async function runSimulation() {
    const baseContract = document.getElementById('base-contract').value;
    const baseTenure = parseInt(document.getElementById('base-tenure').value) || 1;
    const baseTechSupport = document.getElementById('base-techsupport').value;
    const baseSecurity = document.getElementById('base-security').value;
    const basePayment = document.getElementById('base-payment').value;
    const baseMonthly = parseFloat(document.getElementById('base-monthly').value) || 60.0;

    const basePayload = {
        gender: "Male",
        SeniorCitizen: 0,
        Partner: "No",
        Dependents: "No",
        PhoneService: "Yes",
        MultipleLines: "No",
        InternetService: "Fiber optic",
        OnlineSecurity: baseSecurity,
        OnlineBackup: "No",
        DeviceProtection: "No",
        TechSupport: baseTechSupport,
        StreamingTV: "Yes",
        StreamingMovies: "Yes",
        tenure: baseTenure,
        Contract: baseContract,
        PaperlessBilling: "Yes",
        PaymentMethod: basePayment,
        MonthlyCharges: baseMonthly,
        TotalCharges: baseMonthly * baseTenure
    };

    // Calculate Modified Payload
    const simContract = document.getElementById('sim-contract').value;
    const simTech = document.getElementById('sim-techsupport').checked ? "Yes" : "No";
    const simSec = document.getElementById('sim-security').checked ? "Yes" : "No";
    const simPayment = document.getElementById('sim-payment').value;
    const discountPct = parseFloat(document.getElementById('sim-discount-slider').value) || 0;

    const discountedMonthly = Math.round((baseMonthly * (1 - (discountPct / 100))) * 100) / 100;

    const modifiedPayload = {
        ...basePayload,
        Contract: simContract,
        TechSupport: simTech,
        OnlineSecurity: simSec,
        PaymentMethod: simPayment,
        MonthlyCharges: discountedMonthly,
        TotalCharges: discountedMonthly * baseTenure
    };

    try {
        const response = await fetch('/api/simulate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                baseline: basePayload,
                modified: modifiedPayload
            })
        });

        const res = await response.json();
        if (res.success) {
            updateSimulationUI(res.data, baseMonthly, discountedMonthly);
        }
    } catch (e) {
        console.error('Simulation error:', e);
    }
}

function updateSimulationUI(data, baseMonthly, discountedMonthly) {
    const baseProb = data.baseline.churn_probability;
    const simProb = data.simulated.churn_probability;
    const delta = data.probability_delta;

    document.getElementById('sim-base-prob').textContent = `${baseProb}%`;
    document.getElementById('sim-base-tier').textContent = data.baseline.risk_level.toUpperCase();

    document.getElementById('sim-new-prob').textContent = `${simProb}%`;
    document.getElementById('sim-new-tier').textContent = data.simulated.risk_level.toUpperCase();

    // Delta badge
    const deltaBadge = document.getElementById('sim-risk-delta-badge');
    if (delta <= 0) {
        deltaBadge.className = 'px-2 py-0.5 rounded text-xs font-mono font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30';
        deltaBadge.textContent = `${delta}% Churn Risk Delta`;
    } else {
        deltaBadge.className = 'px-2 py-0.5 rounded text-xs font-mono font-bold bg-rose-500/20 text-rose-300 border border-rose-500/30';
        deltaBadge.textContent = `+${delta}% Churn Risk Delta`;
    }

    // Relative reduction percentage
    let relativeReduction = 0;
    if (baseProb > 0) {
        relativeReduction = Math.max(0, Math.round(((baseProb - simProb) / baseProb) * 100));
    }
    document.getElementById('sim-mitigation-pct').textContent = `${relativeReduction}% Relative Risk Drop`;
    document.getElementById('sim-progress-bar').style.width = `${Math.min(100, relativeReduction)}%`;

    // Preserved Annual LTV
    const preservedAnnual = (discountedMonthly * 12).toFixed(2);
    document.getElementById('sim-saved-ltv').textContent = `$${parseFloat(preservedAnnual).toLocaleString()}`;

    // Verdict narrative
    const narrative = document.getElementById('sim-verdict-narrative');
    if (simProb < 35.0) {
        narrative.textContent = `Excellent! Customer risk transitions from ${data.baseline.risk_level} (${baseProb}%) down to ${data.simulated.risk_level} (${simProb}%). High probability of contract retention.`;
    } else if (simProb < baseProb) {
        narrative.textContent = `Good progress. Churn probability lowered by ${Math.abs(delta)}%. Consider pairing with an additional loyalty incentive or extended contract term to reach low risk tier.`;
    } else {
        narrative.textContent = `Current combination yields no retention benefit. Adjust contract term or support services to stabilize customer.`;
    }
}
