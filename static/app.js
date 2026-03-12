// One-Step Catch Claw - Web Frontend Application

// WebSocket connection
let socket = null;
let autoScrollEnabled = true;

// DOM Elements
const elements = {
    deployBtn: document.getElementById('deploy-btn'),
    resetBtn: document.getElementById('reset-btn'),
    clearLogsBtn: document.getElementById('clear-logs'),
    scrollLogsBtn: document.getElementById('scroll-logs'),
    installDirInput: document.getElementById('install-dir'),
    apiKeyInput: document.getElementById('api-key'),
    databaseUrlInput: document.getElementById('database-url'),
    logLevelSelect: document.getElementById('log-level'),
    maxWorkersInput: document.getElementById('max-workers'),
    progressCard: document.querySelector('.progress-card'),
    resultCard: document.querySelector('.result-card'),
    progressFill: document.getElementById('progress-fill'),
    progressPercent: document.getElementById('progress-percent'),
    currentStep: document.getElementById('current-step'),
    spinner: document.getElementById('spinner'),
    statusText: document.getElementById('status-text'),
    logConsole: document.getElementById('log-console'),
    resultTitle: document.getElementById('result-title'),
    resultContent: document.getElementById('result-content'),
    osInfo: document.getElementById('os-info'),
    pythonVersion: document.getElementById('python-version'),
    architecture: document.getElementById('architecture'),
    workDir: document.getElementById('work-dir')
};

// Initialize application
document.addEventListener('DOMContentLoaded', function() {
    initializeWebSocket();
    loadSystemInfo();
    attachEventListeners();
});

// Initialize WebSocket connection
function initializeWebSocket() {
    socket = io();

    socket.on('connect', function() {
        console.log('Connected to deployment server');
        addLog('Connected to deployment server', 'success');
    });

    socket.on('log', function(data) {
        addLog(data.message, data.level);
    });

    socket.on('progress', function(data) {
        updateProgress(data.step, data.progress);
    });

    socket.on('disconnect', function() {
        console.log('Disconnected from deployment server');
        addLog('Disconnected from deployment server', 'warning');
    });
}

// Load system information
async function loadSystemInfo() {
    try {
        const response = await fetch('/api/system-info');
        const info = await response.json();

        elements.osInfo.textContent = `${info.os} ${info.os_version}`;
        elements.pythonVersion.textContent = info.python_version;
        elements.architecture.textContent = info.machine;
        elements.workDir.textContent = info.cwd;
        
        // Fetch visitor IP from a simple endpoint
        try {
            const ipResponse = await fetch('/api/analytics/stats');
            const stats = await ipResponse.json();
            // Just show that tracking is active
            elements.visitorIp.textContent = 'Tracked (see Admin for details)';
        } catch (e) {
            elements.visitorIp.textContent = 'Anonymous';
        }
    } catch (error) {
        console.error('Failed to load system info:', error);
        addLog('Failed to load system information', 'error');
    }
}

// Attach event listeners
function attachEventListeners() {
    elements.deployBtn.addEventListener('click', startDeployment);
    elements.resetBtn.addEventListener('click', resetDeployment);
    elements.clearLogsBtn.addEventListener('click', clearLogs);
    elements.scrollLogsBtn.addEventListener('click', toggleAutoScroll);
}

// Start deployment process
async function startDeployment() {
    // Validate inputs
    const installDir = elements.installDirInput.value.trim() || '~/openclaw';
    
    // Prepare configuration
    const config = {
        api_key: elements.apiKeyInput.value.trim(),
        database_url: elements.databaseUrlInput.value.trim(),
        log_level: elements.logLevelSelect.value,
        max_workers: parseInt(elements.maxWorkersInput.value) || 4
    };

    // Disable deploy button
    elements.deployBtn.disabled = true;
    elements.deployBtn.classList.add('loading');

    // Show progress section
    elements.progressCard.style.display = 'block';
    elements.resultCard.style.display = 'none';

    try {
        const response = await fetch('/api/deploy', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                install_dir: expandPath(installDir),
                config: config
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || 'Failed to start deployment');
        }

        addLog('Deployment started successfully', 'success');
        
        // Poll for completion
        pollStatus();

    } catch (error) {
        console.error('Deployment error:', error);
        addLog(`Error: ${error.message}`, 'error');
        elements.deployBtn.disabled = false;
        elements.deployBtn.classList.remove('loading');
    }
}

// Poll deployment status
async function pollStatus() {
    const pollInterval = setInterval(async () => {
        try {
            const response = await fetch('/api/status');
            const status = await response.json();

            if (status.completed) {
                clearInterval(pollInterval);
                handleCompletion(status);
            }
        } catch (error) {
            console.error('Polling error:', error);
        }
    }, 1000);
}

// Handle deployment completion
function handleCompletion(status) {
    elements.deployBtn.classList.remove('loading');
    elements.spinner.style.display = 'none';

    if (status.success) {
        elements.statusText.textContent = 'Deployment completed successfully!';
        elements.statusText.style.color = 'var(--success-color)';
        elements.resultTitle.textContent = '🎉 Deployment Complete!';
        elements.resultTitle.style.color = 'var(--success-color)';
        elements.resultCard.classList.add('success');
        
        displaySuccessMessage();
    } else {
        elements.statusText.textContent = 'Deployment failed';
        elements.statusText.style.color = 'var(--error-color)';
        elements.resultTitle.textContent = '❌ Deployment Failed';
        elements.resultTitle.style.color = 'var(--error-color)';
        elements.resultCard.classList.add('error');
        
        displayFailureMessage();
    }

    elements.resultCard.style.display = 'block';
    elements.resetBtn.style.display = 'inline-block';
}

// Display success message
function displaySuccessMessage() {
    const installDir = elements.installDirInput.value.trim() || '~/openclaw';
    const expandedPath = expandPath(installDir);
    
    elements.resultContent.innerHTML = `
        <div style="text-align: left;">
            <h3 style="color: var(--success-color); margin-bottom: 1rem;">✅ OpenClaw Successfully Deployed!</h3>
            <p style="margin-bottom: 1rem;"><strong>Installation Directory:</strong> ${expandedPath}</p>
            
            <div style="background: white; padding: 1.5rem; border-radius: 8px; margin: 1rem 0;">
                <h4 style="margin-bottom: 0.75rem;">Next Steps:</h4>
                <ol style="padding-left: 1.5rem; line-height: 2;">
                    <li>Add to PATH: <code style="background: #f0f0f0; padding: 0.25rem 0.5rem; border-radius: 4px;">export PATH="${expandedPath}/bin:$PATH"</code></li>
                    <li>Reload shell: <code style="background: #f0f0f0; padding: 0.25rem 0.5rem; border-radius: 4px;">source ~/.bashrc</code> (or ~/.zshrc)</li>
                    <li>Run OpenClaw: <code style="background: #f0f0f0; padding: 0.25rem 0.5rem; border-radius: 4px;">openclaw</code></li>
                </ol>
            </div>

            <div style="background: #e3f2fd; padding: 1rem; border-radius: 8px; margin-top: 1rem;">
                <p style="margin: 0;"><strong>💡 Tip:</strong> Check the logs above for detailed installation information.</p>
            </div>
        </div>
    `;
}

// Display failure message
function displayFailureMessage() {
    elements.resultContent.innerHTML = `
        <div style="text-align: left;">
            <h3 style="color: var(--error-color); margin-bottom: 1rem;">Deployment Encountered Issues</h3>
            <p style="margin-bottom: 1rem;">Please review the logs above to identify the problem.</p>
            
            <div style="background: white; padding: 1.5rem; border-radius: 8px; margin: 1rem 0;">
                <h4 style="margin-bottom: 0.75rem;">Common Solutions:</h4>
                <ul style="padding-left: 1.5rem; line-height: 2;">
                    <li>Ensure Python 3.8+ is installed</li>
                    <li>Verify Git is installed and accessible</li>
                    <li>Check your internet connection</li>
                    <li>Review error messages in the logs</li>
                </ul>
            </div>

            <button onclick="resetDeployment()" class="btn btn-primary" style="margin-top: 1rem;">
                Try Again
            </button>
        </div>
    `;
}

// Reset deployment state
async function resetDeployment() {
    try {
        await fetch('/api/reset');
        
        // Clear logs
        elements.logConsole.innerHTML = `
            <div class="log-entry info">
                <span class="log-time">${getCurrentTime()}</span>
                <span class="log-message">Ready for new deployment...</span>
            </div>
        `;

        // Hide progress and result cards
        elements.progressCard.style.display = 'none';
        elements.resultCard.style.display = 'none';

        // Re-enable deploy button
        elements.deployBtn.disabled = false;
        elements.deployBtn.classList.remove('loading');
        elements.spinner.style.display = 'block';
        elements.statusText.style.color = 'var(--text-secondary)';
        elements.statusText.textContent = 'Preparing deployment...';

        // Reset progress
        updateProgress('Initializing...', 0);

    } catch (error) {
        console.error('Reset error:', error);
        addLog('Failed to reset deployment state', 'error');
    }
}

// Update progress bar
function updateProgress(step, percent) {
    elements.progressFill.style.width = `${percent}%`;
    elements.progressPercent.textContent = `${percent}%`;
    elements.currentStep.textContent = step;
}

// Add log entry
function addLog(message, level = 'info') {
    const logEntry = document.createElement('div');
    logEntry.className = `log-entry ${level}`;
    
    const timeSpan = document.createElement('span');
    timeSpan.className = 'log-time';
    timeSpan.textContent = getCurrentTime();
    
    const messageSpan = document.createElement('span');
    messageSpan.className = 'log-message';
    messageSpan.textContent = message;
    
    logEntry.appendChild(timeSpan);
    logEntry.appendChild(messageSpan);
    
    elements.logConsole.appendChild(logEntry);

    // Auto-scroll if enabled
    if (autoScrollEnabled) {
        elements.logConsole.scrollTop = elements.logConsole.scrollHeight;
    }
}

// Clear logs
function clearLogs() {
    elements.logConsole.innerHTML = '';
    addLog('Logs cleared', 'info');
}

// Toggle auto-scroll
function toggleAutoScroll() {
    autoScrollEnabled = !autoScrollEnabled;
    elements.scrollLogsBtn.textContent = autoScrollEnabled ? 'Auto-scroll: ON' : 'Auto-scroll: OFF';
    elements.scrollLogsBtn.classList.toggle('btn-primary');
}

// Get current time string
function getCurrentTime() {
    const now = new Date();
    return now.toLocaleTimeString('en-US', { hour12: false });
}

// Expand path (convert ~ to home directory)
function expandPath(path) {
    if (path.startsWith('~')) {
        return path.replace('~', '$HOME');
    }
    return path;
}

// Utility function for animations
function scrollToElement(element) {
    element.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}
