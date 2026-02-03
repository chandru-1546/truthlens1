// TruthLens Background Service Worker
// Handles extension lifecycle and context menu

console.log('TruthLens background service worker loaded');

// Create context menu on installation
chrome.runtime.onInstalled.addListener(() => {
  console.log('TruthLens extension installed');
  
  // Create right-click context menu
  chrome.contextMenus.create({
    id: 'verifySelection',
    title: 'Verify with TruthLens',
    contexts: ['selection']
  });
});

// Handle context menu clicks
chrome.contextMenus.onClicked.addListener((info, tab) => {
  if (info.menuItemId === 'verifySelection') {
    // Get selected text
    const selectedText = info.selectionText;
    
    if (selectedText && selectedText.trim().length > 0) {
      // Store the selected text
      chrome.storage.local.set({ 
        pendingClaim: selectedText.trim() 
      }, () => {
        console.log('Stored claim for verification:', selectedText);
      });
      
      // Open the extension popup (user needs to click icon)
      // Note: Can't open popup programmatically in Manifest V3
      // Show notification instead
      chrome.action.setBadgeText({ 
        text: '!', 
        tabId: tab.id 
      });
      chrome.action.setBadgeBackgroundColor({ 
        color: '#667eea', 
        tabId: tab.id 
      });
      
      // Clear badge after 3 seconds
      setTimeout(() => {
        chrome.action.setBadgeText({ text: '', tabId: tab.id });
      }, 3000);
    }
  }
});

// Listen for messages from popup or content scripts
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  console.log('Background received message:', request);
  
  if (request.action === 'getPendingClaim') {
    // Retrieve pending claim
    chrome.storage.local.get(['pendingClaim'], (result) => {
      sendResponse({ claim: result.pendingClaim || null });
      
      // Clear pending claim after retrieval
      if (result.pendingClaim) {
        chrome.storage.local.remove(['pendingClaim']);
      }
    });
    return true; // Keep message channel open for async response
  }
  
  if (request.action === 'verifyClaim') {
    // Log verification request
    console.log('Verification requested for:', request.claim);
    sendResponse({ status: 'received' });
  }
  
  return true;
});

// Handle extension icon click
chrome.action.onClicked.addListener((tab) => {
  console.log('Extension icon clicked on tab:', tab.id);
});

// Optional: Clear badge when popup opens
chrome.runtime.onConnect.addListener((port) => {
  if (port.name === 'popup') {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs[0]) {
        chrome.action.setBadgeText({ text: '', tabId: tabs[0].id });
      }
    });
  }
});