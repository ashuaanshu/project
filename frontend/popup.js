const API_URL = 'http://localhost:8000';
let scrapedData = [];

document.getElementById('scrapeBtn').addEventListener('click', startScraping);
document.getElementById('downloadBtn').addEventListener('click', downloadCSV);

async function startScraping() {
    const query = document.getElementById('searchQuery').value.trim();
    const maxResults = parseInt(document.getElementById('maxResults').value);
    
    if (!query) {
        showStatus('Please enter a search query', 'error');
        return;
    }
    
    const scrapeBtn = document.getElementById('scrapeBtn');
    const statusDiv = document.getElementById('status');
    const resultsDiv = document.getElementById('results');
    const downloadBtn = document.getElementById('downloadBtn');
    
    scrapeBtn.disabled = true;
    scrapeBtn.textContent = 'Scraping...';
    showStatus('Scraping in progress... Please wait', 'loading');
    resultsDiv.style.display = 'none';
    downloadBtn.style.display = 'none';
    
    try {
        const response = await fetch(`${API_URL}/scrape`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                query: query,
                max_results: maxResults
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        if (data.success) {
            scrapedData = data.data;
            showStatus(`Successfully scraped ${data.total_results} results!`, 'success');
            displayResults(scrapedData);
            downloadBtn.style.display = 'block';
        } else {
            throw new Error('Scraping failed');
        }
        
    } catch (error) {
        showStatus(`Error: ${error.message}. Make sure backend is running!`, 'error');
        console.error('Scraping error:', error);
    } finally {
        scrapeBtn.disabled = false;
        scrapeBtn.textContent = 'Start Scraping';
    }
}

function showStatus(message, type) {
    const statusDiv = document.getElementById('status');
    statusDiv.textContent = message;
    statusDiv.className = `status ${type}`;
    statusDiv.style.display = 'block';
}

function displayResults(results) {
    const resultsDiv = document.getElementById('results');
    resultsDiv.innerHTML = '';
    
    if (results.length === 0) {
        resultsDiv.innerHTML = '<p>No results found</p>';
        resultsDiv.style.display = 'block';
        return;
    }
    
    results.forEach((result, index) => {
        const resultItem = document.createElement('div');
        resultItem.className = 'result-item';
        resultItem.innerHTML = `
            <h3>${index + 1}. ${result.name}</h3>
            <p><strong>Rating:</strong> ${result.rating}</p>
            <p><strong>Address:</strong> ${result.address}</p>
            <p><strong>Phone:</strong> ${result.phone}</p>
            <p><strong>Website:</strong> ${result.website !== 'N/A' ? `<a href="${result.website}" target="_blank" style="color: #4facfe;">Visit</a>` : 'N/A'}</p>
        `;
        resultsDiv.appendChild(resultItem);
    });
    
    resultsDiv.style.display = 'block';
}

function downloadCSV() {
    if (scrapedData.length === 0) {
        showStatus('No data to download', 'error');
        return;
    }
    
    const headers = ['Name', 'Rating', 'Address', 'Phone', 'Website', 'Maps URL'];
    
    const rows = scrapedData.map(item => [
        escapeCsvField(item.name),
        escapeCsvField(item.rating),
        escapeCsvField(item.address),
        escapeCsvField(item.phone),
        escapeCsvField(item.website),
        escapeCsvField(item.maps_url)
    ]);
    
    let csvContent = headers.join(',') + '\n';
    rows.forEach(row => {
        csvContent += row.join(',') + '\n';
    });
    
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', `google_maps_data_${Date.now()}.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    showStatus('CSV downloaded successfully!', 'success');
}

function escapeCsvField(field) {
    if (field === null || field === undefined) {
        return '';
    }
    
    field = String(field);
    
    if (field.includes(',') || field.includes('"') || field.includes('\n')) {
        field = '"' + field.replace(/"/g, '""') + '"';
    }
    
    return field;
}