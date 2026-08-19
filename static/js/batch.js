/**
 * Batch Scoring and CSV Export Controller
 */

let currentBatchData = null;
let currentEnrichedCSV = null;

document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('batch-file-input');
    const filenameDisplay = document.getElementById('selected-filename');
    const processBtn = document.getElementById('process-batch-btn');
    const resetBtn = document.getElementById('reset-batch-btn');
    const searchInput = document.getElementById('table-search-input');
    const riskFilter = document.getElementById('table-filter-risk');
    const downloadBtn = document.getElementById('download-enriched-btn');

    // Trigger file browser on dropzone click
    if (dropZone && fileInput) {
        dropZone.addEventListener('click', () => fileInput.click());

        dropZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropZone.classList.add('border-indigo-500', 'bg-indigo-950/20');
        });

        dropZone.addEventListener('dragleave', () => {
            dropZone.classList.remove('border-indigo-500', 'bg-indigo-950/20');
        });

        dropZone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropZone.classList.remove('border-indigo-500', 'bg-indigo-950/20');
            if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
                fileInput.files = e.dataTransfer.files;
                handleFileSelected(e.dataTransfer.files[0]);
            }
        });

        fileInput.addEventListener('change', () => {
            if (fileInput.files && fileInput.files.length > 0) {
                handleFileSelected(fileInput.files[0]);
            }
        });
    }

    function handleFileSelected(file) {
        if (!file.name.endsWith('.csv')) {
            alert('Please select a valid CSV file.');
            return;
        }
        filenameDisplay.textContent = `Selected: ${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
        filenameDisplay.classList.remove('hidden');
        processBtn.disabled = false;
    }

    // Process Batch Scoring
    if (processBtn) {
        processBtn.addEventListener('click', async () => {
            if (!fileInput.files || fileInput.files.length === 0) return;

            const file = fileInput.files[0];
            const formData = new FormData();
            formData.append('file', file);

            processBtn.disabled = true;
            processBtn.innerHTML = `
                <div class="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
                <span>Scoring ${file.name}...</span>
            `;

            try {
                const response = await fetch('/api/batch-predict', {
                    method: 'POST',
                    body: formData
                });

                const data = await response.json();
                processBtn.disabled = false;
                processBtn.innerHTML = `<i data-lucide="play" class="w-4 h-4"></i> Run Batch Machine Learning Scoring`;

                if (!data.success) {
                    alert('Batch scoring error: ' + (data.error || 'Unknown error'));
                    return;
                }

                currentBatchData = data.preview_records;
                currentEnrichedCSV = data.csv_content;
                renderBatchResults(data.summary, data.preview_records);

            } catch (err) {
                processBtn.disabled = false;
                processBtn.innerHTML = `<i data-lucide="play" class="w-4 h-4"></i> Run Batch Machine Learning Scoring`;
                alert('Server error processing CSV: ' + err.message);
            }
            lucide.createIcons();
        });
    }

    // Reset Batch
    if (resetBtn) {
        resetBtn.addEventListener('click', () => {
            if (fileInput) fileInput.value = '';
            filenameDisplay.classList.add('hidden');
            processBtn.disabled = true;
            document.getElementById('batch-results-container').classList.add('hidden');
            currentBatchData = null;
            currentEnrichedCSV = null;
        });
    }

    // Filter and search table
    if (searchInput && riskFilter) {
        searchInput.addEventListener('input', applyTableFilters);
        riskFilter.addEventListener('change', applyTableFilters);
    }

    // Download enriched CSV
    if (downloadBtn) {
        downloadBtn.addEventListener('click', () => {
            if (!currentEnrichedCSV) return;
            const blob = new Blob([currentEnrichedCSV], { type: 'text/csv;charset=utf-8;' });
            const link = document.createElement('a');
            const url = URL.createObjectURL(blob);
            link.setAttribute('href', url);
            link.setAttribute('download', `churn_scored_customers_${Date.now()}.csv`);
            link.style.visibility = 'hidden';
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        });
    }
});

function renderBatchResults(summary, previewRecords) {
    const container = document.getElementById('batch-results-container');
    
    document.getElementById('batch-total-count').textContent = summary.total_records.toLocaleString();
    document.getElementById('batch-churn-count').textContent = summary.predicted_churn_count.toLocaleString();
    document.getElementById('batch-churn-rate').textContent = `${summary.predicted_churn_rate}% flagged for churn`;
    document.getElementById('batch-revenue-risk').textContent = `$${summary.revenue_at_risk.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
    
    const highAndCritical = (summary.risk_breakdown.High || 0) + (summary.risk_breakdown.Critical || 0);
    document.getElementById('batch-high-risk-count').textContent = highAndCritical.toLocaleString();

    renderTableRows(previewRecords);
    container.classList.remove('hidden');
    lucide.createIcons();
}

function renderTableRows(records) {
    const tbody = document.getElementById('batch-table-body');
    tbody.innerHTML = '';

    if (!records || records.length === 0) {
        tbody.innerHTML = `<tr><td colspan="8" class="p-4 text-center text-slate-500 font-sans">No matching records found.</td></tr>`;
        return;
    }

    records.forEach(row => {
        const isChurn = row.Predicted_Churn === 'Likely to Churn';
        const risk = row.Risk_Level || 'Medium';

        let riskBadgeClass = 'bg-rose-500/20 text-rose-300 border border-rose-500/30';
        if (risk === 'Low') riskBadgeClass = 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30';
        else if (risk === 'Medium') riskBadgeClass = 'bg-amber-500/20 text-amber-300 border border-amber-500/30';
        else if (risk === 'High') riskBadgeClass = 'bg-orange-500/20 text-orange-300 border border-orange-500/30';

        const tr = document.createElement('tr');
        tr.className = 'hover:bg-slate-800/40 transition-colors';
        tr.innerHTML = `
            <td class="p-3 font-semibold text-white">${row.customerID || 'N/A'}</td>
            <td class="p-3">${row.tenure || '0'} mos</td>
            <td class="p-3 font-sans">${row.Contract || 'Month-to-month'}</td>
            <td class="p-3 font-sans">${row.InternetService || 'DSL'}</td>
            <td class="p-3">$${parseFloat(row.MonthlyCharges || 0).toFixed(2)}</td>
            <td class="p-3 font-sans">
                <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-semibold ${isChurn ? 'bg-rose-500/10 text-rose-400' : 'bg-emerald-500/10 text-emerald-400'}">
                    ${isChurn ? '🚨 Churn' : '🟢 Retain'}
                </span>
            </td>
            <td class="p-3 font-bold ${isChurn ? 'text-rose-400' : 'text-emerald-400'}">${row.Churn_Probability_Pct}%</td>
            <td class="p-3">
                <span class="px-2 py-0.5 rounded text-[10px] uppercase font-bold ${riskBadgeClass}">${risk}</span>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

function applyTableFilters() {
    if (!currentBatchData) return;

    const searchTerm = document.getElementById('table-search-input').value.toLowerCase().trim();
    const riskSelected = document.getElementById('table-filter-risk').value;

    const filtered = currentBatchData.filter(row => {
        const matchesSearch = !searchTerm || 
            (row.customerID && String(row.customerID).toLowerCase().includes(searchTerm)) ||
            (row.Contract && String(row.Contract).toLowerCase().includes(searchTerm)) ||
            (row.PaymentMethod && String(row.PaymentMethod).toLowerCase().includes(searchTerm));

        const matchesRisk = (riskSelected === 'ALL') || (row.Risk_Level === riskSelected);

        return matchesSearch && matchesRisk;
    });

    renderTableRows(filtered);
}
