// TruthLens Extension - Popup Script

const API_URL = 'http://localhost:8000/api/v1';

// DOM elements
const claimInput = document.getElementById('claimInput');
const verifyBtn = document.getElementById('verifyBtn');
const verifySelectionBtn = document.getElementById('verifySelectionBtn');
const loadingState = document.getElementById('loadingState');
const resultsSection = document.getElementById('resultsSection');
const errorState = document.getElementById('errorState');
const retryBtn = document.getElementById('retryBtn');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    checkForSelectedText();
});

function setupEventListeners() {
    verifyBtn.addEventListener('click', () => {
        const claim = claimInput.value.trim();
        if (claim) {
            verifyClaim(claim);
        }
    });

    verifySelectionBtn.addEventListener('click', async () => {
        const selectedText = await getSelectedText();
        if (selectedText) {
            claimInput.value = selectedText;
            verifyClaim(selectedText);
        } else {
            showError('No text selected. Please select text on the page.');
        }
    });

    retryBtn.addEventListener('click', () => {
        const claim = claimInput.value.trim();
        if (claim) {
            verifyClaim(claim);
        }
    });
}

async function checkForSelectedText() {
    const selectedText = await getSelectedText();
    if (selectedText) {
        claimInput.value = selectedText;
    }
}

async function getSelectedText() {
    try {
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
        const result = await chrome.scripting.executeScript({
            target: { tabId: tab.id },
            func: () => window.getSelection().toString()
        });
        return result[0]?.result?.trim() || '';
    } catch (error) {
        console.error('Error getting selected text:', error);
        return '';
    }
}

async function verifyClaim(claim) {
    // Show loading state
    showLoading();

    try {
        const response = await fetch(`${API_URL}/verify`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                claim: claim,
                language: 'en'
            })
        });

        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }

        const data = await response.json();
        displayResults(data);

    } catch (error) {
        console.error('Verification error:', error);
        showError(error.message || 'Failed to verify claim. Please check if the backend is running.');
    }
}

function showLoading() {
    loadingState.classList.remove('hidden');
    resultsSection.classList.add('hidden');
    errorState.classList.add('hidden');
    verifyBtn.disabled = true;
    verifySelectionBtn.disabled = true;
}

function hideLoading() {
    loadingState.classList.add('hidden');
    verifyBtn.disabled = false;
    verifySelectionBtn.disabled = false;
}

function displayResults(data) {
    hideLoading();
    resultsSection.classList.remove('hidden');

    // Display verdict
    const verdictBadge = document.getElementById('verdictBadge');
    const verdictText = document.querySelector('.verdict-text');
    const confidenceScore = document.querySelector('.confidence-score');
    const verdictIcon = document.querySelector('.verdict-icon');

    verdictText.textContent = data.verdict;
    confidenceScore.textContent = `${Math.round(data.confidence * 100)}%`;

    // Set verdict style
    verdictBadge.className = 'verdict-badge';
    if (data.verdict === 'Likely Real') {
        verdictBadge.classList.add('likely-real');
        verdictIcon.textContent = '✓';
    } else if (data.verdict === 'Misleading') {
        verdictBadge.classList.add('misleading');
        verdictIcon.textContent = '⚠';
    } else {
        verdictBadge.classList.add('unverified');
        verdictIcon.textContent = '✗';
    }

    // Display explanation
    document.getElementById('explanationText').textContent = data.explanation;

    // Display reasoning steps
    const reasoningSteps = document.getElementById('reasoningSteps');
    reasoningSteps.innerHTML = '';
    data.reasoning_steps.forEach(step => {
        const li = document.createElement('li');
        li.textContent = step;
        reasoningSteps.appendChild(li);
    });

    // Display evidence
    const evidenceList = document.getElementById('evidenceList');
    evidenceList.innerHTML = '';
    data.evidence.forEach(evidence => {
        const item = createEvidenceItem(evidence);
        evidenceList.appendChild(item);
    });

    // Display warnings
    const warningsSection = document.getElementById('warningsSection');
    const warningsList = document.getElementById('warningsList');
    
    if (data.warnings && data.warnings.length > 0) {
        warningsSection.classList.remove('hidden');
        warningsList.innerHTML = '';
        data.warnings.forEach(warning => {
            const li = document.createElement('li');
            li.textContent = warning;
            warningsList.appendChild(li);
        });
    } else {
        warningsSection.classList.add('hidden');
    }

    // Display disclaimer
    document.getElementById('disclaimerText').textContent = data.disclaimer;
}

function createEvidenceItem(evidence) {
    const div = document.createElement('div');
    div.className = 'evidence-item';

    const title = document.createElement('div');
    title.className = 'evidence-title';
    title.textContent = evidence.title;

    const snippet = document.createElement('div');
    snippet.className = 'evidence-snippet';
    snippet.textContent = evidence.snippet;

    const meta = document.createElement('div');
    meta.className = 'evidence-meta';

    const link = document.createElement('a');
    link.className = 'evidence-link';
    link.href = evidence.url;
    link.target = '_blank';
    link.textContent = 'View Source →';

    const reliability = document.createElement('span');
    reliability.textContent = `Reliability: ${Math.round(evidence.reliability_score * 100)}%`;

    meta.appendChild(reliability);
    meta.appendChild(link);

    div.appendChild(title);
    div.appendChild(snippet);
    div.appendChild(meta);

    return div;
}

function showError(message) {
    hideLoading();
    errorState.classList.remove('hidden');
    document.getElementById('errorMessage').textContent = message;
}