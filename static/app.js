const STORE_ID = "STORE_APEX_001";

async function fetchMetrics() {
    try {
        const response = await fetch(`/stores/${STORE_ID}/metrics`);
        const data = await response.json();
        
        document.getElementById('val-visitors').innerText = data.unique_visitors || 0;
        document.getElementById('val-conversion').innerText = `${(data.conversion_rate * 100).toFixed(1)}%`;
        
        const queueDepth = data.queue_depth || 0;
        const queueEl = document.getElementById('val-queue');
        queueEl.innerText = queueDepth;
        if (queueDepth > 5) {
            queueEl.classList.add('alert');
        } else {
            queueEl.classList.remove('alert');
        }
        
    } catch (e) {
        console.error("Error fetching metrics", e);
    }
}

async function fetchFunnel() {
    try {
        const response = await fetch(`/stores/${STORE_ID}/funnel`);
        const data = await response.json();
        const funnel = data.funnel;
        
        const maxVal = funnel.entry || 1;
        const container = document.getElementById('funnel-container');
        container.innerHTML = '';
        
        const stages = [
            { label: 'Store Entry', val: funnel.entry },
            { label: 'Zone Visited', val: funnel.zone_visit },
            { label: 'Billing Queue', val: funnel.billing_queue },
            { label: 'Purchased', val: funnel.purchase }
        ];
        
        stages.forEach(stage => {
            const width = (stage.val / maxVal) * 100;
            const html = `
                <div class="funnel-row">
                    <div class="funnel-label">${stage.label}</div>
                    <div class="funnel-bar-container">
                        <div class="funnel-bar" style="width: ${Math.max(width, 2)}%;"></div>
                    </div>
                    <div class="funnel-val">${stage.val}</div>
                </div>
            `;
            container.innerHTML += html;
        });

    } catch (e) {
        console.error("Error fetching funnel", e);
    }
}

async function fetchAnomalies() {
    try {
        const response = await fetch(`/stores/${STORE_ID}/anomalies`);
        const data = await response.json();
        
        const list = document.getElementById('anomalies-list');
        list.innerHTML = '';
        
        if (data.length === 0) {
            list.innerHTML = '<div style="color:var(--text-muted)">All clear. No anomalies detected.</div>';
            return;
        }

        data.forEach(anomaly => {
            const levelClass = anomaly.severity === 'WARN' ? 'warn' : 'critical';
            const html = `
                <li class="anomaly-item ${levelClass}">
                    <div class="anomaly-title">${anomaly.type.replace('_', ' ')}</div>
                    <div class="anomaly-action">Action: ${anomaly.suggested_action}</div>
                </li>
            `;
            list.innerHTML += html;
        });
        
    } catch (e) {
        console.error("Error fetching anomalies", e);
    }
}


function updateDashboard() {
    fetchMetrics();
    fetchFunnel();
    fetchAnomalies();
}

// Initial fetch
updateDashboard();
// Long polling
setInterval(updateDashboard, 2000);
