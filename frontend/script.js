// Setup Defaults
document.getElementById('start_date').valueAsDate = new Date();
Chart.defaults.color = '#64748b'; // Updated for light theme
Chart.defaults.font.family = "'Space Grotesk', sans-serif";

let globalData = null; 
let timelineChart = null;
let costChart = null;

// View Switching Logic
function switchView(viewName) {
    // Update nav buttons
    document.querySelectorAll('.header-nav .nav-btn').forEach(btn => btn.classList.remove('active'));
    event.currentTarget.classList.add('active');
    
    // Hide all views
    document.querySelectorAll('.view-section').forEach(sec => {
        sec.classList.remove('active');
        setTimeout(() => sec.style.display = 'none', 400); // Wait for opacity transition
    });
    
    // Show target view
    const target = document.getElementById(`view-${viewName}`);
    setTimeout(() => {
        target.style.display = 'block';
        // Small delay to allow display block to apply before adding opacity class
        setTimeout(() => target.classList.add('active'), 50);
    }, 400);
}

document.getElementById('forecast-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    await fetchAndRenderData(false);
});

async function fetchAndRenderData(isScenario = false, scenBudget = null, scenTax = null) {
    const btn = isScenario ? document.querySelector('.scenario-controls .btn-primary') : document.getElementById('submit-btn');
    const originalText = btn.innerHTML;
    btn.innerHTML = '<div class="loader" style="display:block; margin: 0 auto;"></div>';
    
    const budget = isScenario ? scenBudget : parseFloat(document.getElementById('budget').value);
    const tax = isScenario ? scenTax : parseFloat(document.getElementById('tax').value) / 100.0;
    
    const payload = {
        budget_cr: budget,
        tax_rate: tax,
        start_date: document.getElementById('start_date').value,
        duration_months: parseInt(document.getElementById('duration').value),
        location: document.getElementById('location').value,
        tower_type: document.getElementById('tower').value,
        substation_type: document.getElementById('substation').value
    };

    try {
        const response = await fetch('http://localhost:8002/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await response.json();
        if(data.detail) throw new Error("Validation Error: Please check inputs.");

        if(isScenario) {
            renderScenarioResults(data);
        } else {
            globalData = data;
            document.getElementById('main-content').style.display = 'block';
            renderDashboard(data);
            // Ensure we are on the dashboard view
            document.querySelector('.header-nav .nav-btn:first-child').click();
        }

    } catch (err) {
        alert(err.message);
    } finally {
        btn.innerHTML = originalText;
    }
}

function renderDashboard(data) {
    // 1. AI Explanatory Agent
    document.getElementById('ai-explanation').innerText = data.ai.explanation;
    
    const r = data.ai.risks;
    updateBadge('risk-budget', 'Budget Risk', r.budget_risk);
    updateBadge('risk-shortage', 'Shortage Risk', r.shortage_risk);
    updateBadge('risk-delay', 'Delay Risk', r.delay_risk);
    updateBadge('risk-overstock', 'Overstock Risk', r.overstock_risk);

    const sugBox = document.getElementById('ai-suggestions');
    sugBox.innerHTML = data.ai.suggestions.map(s => `<p>${s}</p>`).join('');

    // 2. Inventory Metrics
    const inv = data.inventory;
    ['steel', 'cement', 'conductor'].forEach(mat => {
        let key = mat === 'steel' ? 'steel_tons' : (mat === 'cement' ? 'cement_m3' : 'conductors_km');
        document.getElementById(`eoq-${mat}`).innerText = inv[key].eoq.toLocaleString();
        document.getElementById(`rop-${mat}`).innerText = inv[key].rop.toLocaleString();
        document.getElementById(`ss-${mat}`).innerText = inv[key].safety_stock.toLocaleString();
    });

    // 3. Render Table
    renderTable('weekly'); 
    document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
    document.querySelector('.tab[data-period="weekly"]').classList.add('active');

    // 4. Render KPI Charts
    renderCharts(data);
}

function updateBadge(id, prefix, level) {
    const el = document.getElementById(id);
    el.innerText = `${prefix}: ${level}`;
    el.className = `badge ${level.toLowerCase()}`;
}

// Table Tabs
document.querySelectorAll('.tab').forEach(btn => {
    btn.addEventListener('click', (e) => {
        document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
        e.target.classList.add('active');
        renderTable(e.target.dataset.period);
    });
});

function renderTable(period) {
    const tbody = document.getElementById('schedule-tbody');
    tbody.innerHTML = '';
    const arr = globalData.schedule[period];
    if(!arr) return;

    arr.forEach(row => {
        tbody.innerHTML += `
            <tr>
                <td>${row.period}</td>
                <td>${row.steel_tons.toLocaleString()}</td>
                <td>${row.cement_m3.toLocaleString()}</td>
                <td>${row.conductors_km.toLocaleString()}</td>
                <td>${row.transformers_count.toLocaleString()}</td>
            </tr>
        `;
    });
}

function renderCharts(data) {
    if(timelineChart) timelineChart.destroy();
    if(costChart) costChart.destroy();

    const monthlyData = data.schedule.monthly;
    const labels = monthlyData.map(d => d.period);
    
    const ctxTime = document.getElementById('timelineChart').getContext('2d');
    timelineChart = new Chart(ctxTime, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                { label: 'Steel (T)', data: monthlyData.map(d=>d.steel_tons), borderColor: '#4f46e5', tension: 0.4 },
                { label: 'Cement (m³)', data: monthlyData.map(d=>d.cement_m3), borderColor: '#0ea5e9', tension: 0.4 }
            ]
        },
        options: { responsive: true, maintainAspectRatio: false }
    });

    const c = data.costs;
    const ctxCost = document.getElementById('costChart').getContext('2d');
    costChart = new Chart(ctxCost, {
        type: 'doughnut',
        data: {
            labels: ['Procurement', 'Transportation', 'Tax'],
            datasets: [{
                data: [c.procurement_inr, c.transport_inr, c.tax_inr],
                backgroundColor: ['#4f46e5', '#10b981', '#f59e0b'],
                borderWidth: 0
            }]
        },
        options: { responsive: true, maintainAspectRatio: false, cutout: '70%' }
    });
}

// What-If Scenario Logic
function openScenarioModal() {
    if(!globalData) {
        alert("Please generate a master plan first.");
        return;
    }
    document.getElementById('scen-budget').value = document.getElementById('budget').value * 0.85; 
    document.getElementById('scen-tax').value = document.getElementById('tax').value;
    document.getElementById('scenario-modal').style.display = 'flex';
}
function closeScenarioModal() { document.getElementById('scenario-modal').style.display = 'none'; }

async function runScenario() {
    const sb = parseFloat(document.getElementById('scen-budget').value);
    const st = parseFloat(document.getElementById('scen-tax').value) / 100.0;
    await fetchAndRenderData(true, sb, st);
}

function renderScenarioResults(newData) {
    document.getElementById('scenario-results').style.display = 'block';
    
    const baseCost = globalData.costs.total_inr;
    const newCost = newData.costs.total_inr;
    const delta = newCost - baseCost;
    
    document.getElementById('base-cost').innerText = `₹${baseCost.toLocaleString('en-IN')}`;
    document.getElementById('new-cost').innerText = `₹${newCost.toLocaleString('en-IN')}`;
    
    const deltaEl = document.getElementById('delta-cost');
    deltaEl.innerText = `${delta > 0 ? '+' : ''}₹${delta.toLocaleString('en-IN')}`;
    deltaEl.style.color = delta > 0 ? '#ef4444' : '#10b981'; 
}
