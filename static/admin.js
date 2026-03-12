// Admin Dashboard JavaScript

let statsUpdateInterval = null;
let charts = {};

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    loadStatistics();
    loadVisitors();
    loadLogs();
    loadDeployments();
    
    // Auto-refresh every 30 seconds
    statsUpdateInterval = setInterval(() => {
        loadStatistics();
        loadVisitors();
        loadLogs();
        loadDeployments();
    }, 30000);
});

// Load statistics
async function loadStatistics() {
    try {
        const response = await fetch('/api/analytics/stats');
        const stats = await response.json();
        
        // Update stat cards
        document.getElementById('total-visitors').textContent = stats.total_visitors || 0;
        document.getElementById('today-visitors').textContent = stats.today_visitors || 0;
        document.getElementById('total-pageviews').textContent = stats.total_page_views || 0;
        document.getElementById('successful-deployments').textContent = stats.successful_deployments || 0;
        document.getElementById('failed-deployments').textContent = stats.failed_deployments || 0;
        document.getElementById('success-rate').textContent = `${(stats.success_rate || 0).toFixed(1)}%`;
        
        // Update charts
        updateCharts(stats);
        
    } catch (error) {
        console.error('Failed to load statistics:', error);
    }
}

// Update charts
function updateCharts(stats) {
    // Hourly Traffic Chart
    createChart('hourlyTrafficChart', 'line', {
        labels: stats.hourly_traffic?.map(h => `${h.hour}:00`) || [],
        datasets: [{
            label: 'Visitors',
            data: stats.hourly_traffic?.map(h => h.count) || [],
            borderColor: '#4f46e5',
            backgroundColor: 'rgba(79, 70, 229, 0.1)',
            tension: 0.4,
            fill: true
        }]
    }, {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { display: false }
        },
        scales: {
            y: { beginAtZero: true }
        }
    });
    
    // Daily Traffic Chart
    createChart('dailyTrafficChart', 'bar', {
        labels: stats.daily_traffic?.map(d => d.date) || [],
        datasets: [{
            label: 'Visitors',
            data: stats.daily_traffic?.map(d => d.count) || [],
            backgroundColor: '#10b981'
        }]
    }, {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { display: false }
        },
        scales: {
            y: { beginAtZero: true }
        }
    });
    
    // Browser Distribution Chart
    createChart('browserChart', 'doughnut', {
        labels: stats.top_browsers?.map(b => b.browser) || [],
        datasets: [{
            data: stats.top_browsers?.map(b => b.count) || [],
            backgroundColor: [
                '#4f46e5',
                '#10b981',
                '#f59e0b',
                '#ef4444',
                '#3b82f6'
            ]
        }]
    }, {
        responsive: true,
        maintainAspectRatio: false
    });
    
    // Device Types Chart
    createChart('deviceChart', 'pie', {
        labels: stats.device_types?.map(d => d.device_type) || [],
        datasets: [{
            data: stats.device_types?.map(d => d.count) || [],
            backgroundColor: [
                '#4f46e5',
                '#10b981',
                '#f59e0b'
            ]
        }]
    }, {
        responsive: true,
        maintainAspectRatio: false
    });
}

// Create or update chart
function createChart(canvasId, type, data, options) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    
    if (charts[canvasId]) {
        charts[canvasId].destroy();
    }
    
    charts[canvasId] = new Chart(canvas, {
        type: type,
        data: data,
        options: options
    });
}

// Load visitors
async function loadVisitors() {
    try {
        const response = await fetch('/api/analytics/visitors?limit=20');
        const visitors = await response.json();
        
        const tbody = document.getElementById('visitors-table');
        if (!visitors || visitors.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="loading">No visitors yet</td></tr>';
            return;
        }
        
        tbody.innerHTML = visitors.map(v => `
            <tr>
                <td class="ip-address">${v.ip_address}</td>
                <td>${v.browser || 'Unknown'}</td>
                <td>${v.os || 'Unknown'}</td>
                <td>${v.device_type || 'Desktop'}</td>
                <td>${v.visit_count || 1}</td>
                <td class="timestamp">${formatTimestamp(v.last_visit)}</td>
            </tr>
        `).join('');
        
    } catch (error) {
        console.error('Failed to load visitors:', error);
        document.getElementById('visitors-table').innerHTML = 
            '<tr><td colspan="6" class="loading">Failed to load</td></tr>';
    }
}

// Load logs
async function loadLogs() {
    try {
        const response = await fetch('/api/analytics/logs?limit=20');
        const logs = await response.json();
        
        const tbody = document.getElementById('logs-table');
        if (!logs || logs.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="loading">No logs yet</td></tr>';
            return;
        }
        
        tbody.innerHTML = logs.map(log => `
            <tr>
                <td class="timestamp">${formatTimestamp(log.timestamp)}</td>
                <td class="ip-address">${log.ip_address}</td>
                <td>${log.operation_type}</td>
                <td>${log.operation_name}</td>
                <td>${getStatusBadge(log.status)}</td>
                <td>${log.duration_ms ? log.duration_ms + 'ms' : '-'}</td>
            </tr>
        `).join('');
        
    } catch (error) {
        console.error('Failed to load logs:', error);
        document.getElementById('logs-table').innerHTML = 
            '<tr><td colspan="6" class="loading">Failed to load</td></tr>';
    }
}

// Load deployments
async function loadDeployments() {
    try {
        const response = await fetch('/api/analytics/deployments?limit=20');
        const deployments = await response.json();
        
        const tbody = document.getElementById('deployments-table');
        if (!deployments || deployments.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="loading">No deployments yet</td></tr>';
            return;
        }
        
        tbody.innerHTML = deployments.map(d => {
            const progress = d.steps_completed && d.total_steps 
                ? Math.round((d.steps_completed / d.total_steps) * 100) 
                : 0;
            
            let duration = '-';
            if (d.started_at && d.completed_at) {
                const start = new Date(d.started_at);
                const end = new Date(d.completed_at);
                const diff = Math.round((end - start) / 1000);
                duration = diff < 60 ? `${diff}s` : `${Math.round(diff / 60)}m ${diff % 60}s`;
            } else if (d.started_at) {
                const start = new Date(d.started_at);
                const diff = Math.round((new Date() - start) / 1000);
                duration = diff < 60 ? `${diff}s` : `${Math.round(diff / 60)}m ${diff % 60}s`;
            }
            
            return `
                <tr>
                    <td>#${d.id}</td>
                    <td class="ip-address">${d.ip_address}</td>
                    <td>${d.install_dir || '-'}</td>
                    <td>${getStatusBadge(d.status)}</td>
                    <td>
                        <div class="progress-mini">
                            <div class="progress-mini-fill" style="width: ${progress}%"></div>
                        </div>
                        <small>${progress}%</small>
                    </td>
                    <td class="timestamp">${formatTimestamp(d.started_at)}</td>
                    <td>${duration}</td>
                </tr>
            `;
        }).join('');
        
    } catch (error) {
        console.error('Failed to load deployments:', error);
        document.getElementById('deployments-table').innerHTML = 
            '<tr><td colspan="7" class="loading">Failed to load</td></tr>';
    }
}

// Get status badge HTML
function getStatusBadge(status) {
    const statusClass = {
        'success': 'success',
        'completed': 'success',
        'error': 'error',
        'failed': 'error',
        'warning': 'warning',
        'info': 'info',
        'running': 'running',
        'started': 'running'
    }[status?.toLowerCase()] || 'info';
    
    return `<span class="status-badge ${statusClass}">${status}</span>`;
}

// Format timestamp
function formatTimestamp(timestamp) {
    if (!timestamp) return '-';
    const date = new Date(timestamp);
    return date.toLocaleString('en-US', {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Refresh logs manually
function refreshLogs() {
    loadLogs();
    loadDeployments();
}

// Clear logs (visual only - doesn't clear database)
function clearLogs() {
    document.getElementById('logs-table').innerHTML = 
        '<tr><td colspan="6" class="loading">Logs cleared</td></tr>';
}

// Cleanup on page unload
window.addEventListener('beforeunload', function() {
    if (statsUpdateInterval) {
        clearInterval(statsUpdateInterval);
    }
});
