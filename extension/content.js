// TruthLens Content Script
// Runs on all web pages to detect and handle text selection

console.log('TruthLens content script loaded on:', window.location.href);

// Store selected text globally
let currentSelection = '';

// Listen for text selection
document.addEventListener('mouseup', () => {
  const selection = window.getSelection();
  const selectedText = selection.toString().trim();
  
  if (selectedText.length > 0) {
    currentSelection = selectedText;
    console.log('Text selected:', selectedText.substring(0, 50) + '...');
  }
});

// Listen for keyboard selection (Ctrl+C, Ctrl+A, etc.)
document.addEventListener('keyup', (event) => {
  // Check for common selection shortcuts
  if (event.ctrlKey || event.metaKey || event.shiftKey) {
    const selection = window.getSelection();
    const selectedText = selection.toString().trim();
    
    if (selectedText.length > 0) {
      currentSelection = selectedText;
      console.log('Text selected via keyboard:', selectedText.substring(0, 50) + '...');
    }
  }
});

// Listen for double-click selection
document.addEventListener('dblclick', () => {
  setTimeout(() => {
    const selection = window.getSelection();
    const selectedText = selection.toString().trim();
    
    if (selectedText.length > 0) {
      currentSelection = selectedText;
      console.log('Text selected via double-click:', selectedText.substring(0, 50) + '...');
    }
  }, 10);
});

// Function to get current selection
function getCurrentSelection() {
  const selection = window.getSelection();
  const selectedText = selection.toString().trim();
  return selectedText || currentSelection;
}

// Listen for messages from popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  console.log('Content script received message:', request);
  
  if (request.action === 'getSelection') {
    const selectedText = getCurrentSelection();
    console.log('Returning selection to popup:', selectedText);
    sendResponse({ 
      selection: selectedText,
      url: window.location.href,
      title: document.title
    });
    return true;
  }
  
  if (request.action === 'highlightText') {
    // Future feature: highlight verified text on page
    console.log('Highlight request received');
    sendResponse({ status: 'acknowledged' });
    return true;
  }
});

// Optional: Create floating verification button when text is selected
let floatingButton = null;

function showFloatingButton(x, y) {
  // Remove existing button
  if (floatingButton) {
    floatingButton.remove();
  }
  
  // Create button
  floatingButton = document.createElement('div');
  floatingButton.id = 'truthlens-floating-button';
  floatingButton.innerHTML = '🔍 Verify';
  floatingButton.style.cssText = `
    position: absolute;
    left: ${x}px;
    top: ${y + 20}px;
    background: #667eea;
    color: white;
    padding: 8px 12px;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    z-index: 999999;
    box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  `;
  
  // Add click handler
  floatingButton.addEventListener('click', () => {
    const selectedText = getCurrentSelection();
    
    // Send to background script
    chrome.runtime.sendMessage({
      action: 'verifyClaim',
      claim: selectedText
    });
    
    // Store for popup
    chrome.storage.local.set({ pendingClaim: selectedText });
    
    // Remove button
    floatingButton.remove();
    floatingButton = null;
    
    // Show notification
    showNotification('Click the TruthLens icon to see results');
  });
  
  document.body.appendChild(floatingButton);
  
  // Auto-remove after 5 seconds
  setTimeout(() => {
    if (floatingButton) {
      floatingButton.remove();
      floatingButton = null;
    }
  }, 5000);
}

// Show floating button on text selection (optional feature)
// Uncomment to enable:
/*
document.addEventListener('mouseup', (event) => {
  const selection = window.getSelection();
  const selectedText = selection.toString().trim();
  
  if (selectedText.length > 10) {
    showFloatingButton(event.pageX, event.pageY);
  } else if (floatingButton) {
    floatingButton.remove();
    floatingButton = null;
  }
});
*/

// Helper function to show notifications
function showNotification(message) {
  const notification = document.createElement('div');
  notification.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    background: #667eea;
    color: white;
    padding: 12px 20px;
    border-radius: 6px;
    font-size: 14px;
    z-index: 999999;
    box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  `;
  notification.textContent = message;
  
  document.body.appendChild(notification);
  
  // Auto-remove after 3 seconds
  setTimeout(() => {
    notification.remove();
  }, 3000);
}

// Clean up when page unloads
window.addEventListener('beforeunload', () => {
  if (floatingButton) {
    floatingButton.remove();
  }
});

console.log('TruthLens content script ready');