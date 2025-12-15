const API_URL = 'http://localhost:8000';

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'startScrape') {
    handleScraping(request.query, request.maxResults);
  }
  return true;
});

async function handleScraping(query, maxResults) {
  try {
    await chrome.storage.local.set({ scrapingStatus: 'scraping', scrapingQuery: query, scrapedData: [] });
    
    const response = await fetch(`${API_URL}/scrape`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, max_results: maxResults })
    });
    
    const data = await response.json();
    
    if (data.success) {
      await chrome.storage.local.set({
        scrapingStatus: 'completed',
        scrapedData: data.data,
        lastQuery: query
      });
      
      chrome.notifications.create({
        type: 'basic',
        iconUrl: 'icon48.png',
        title: 'Scraping Done!',
        message: `Found ${data.total_results} places`
      });
    }
  } catch (error) {
    await chrome.storage.local.set({ scrapingStatus: 'error', errorMessage: error.message });
    chrome.notifications.create({
      type: 'basic',
      iconUrl: 'icon48.png',
      title: 'Scraping Failed',
      message: error.message
    });
  }
}

chrome.runtime.onInstalled.addListener(() => {
  chrome.storage.local.set({ scrapingStatus: 'idle', scrapedData: [] });
});