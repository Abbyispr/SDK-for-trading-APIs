const API_BASE = "http://127.0.0.1:5001/api/v1";
const API_KEY = "sk_live_bajaj_api_2026";
let currentSide = "BUY";
let symbolPrices = {};

// DOM Elements
const instrumentList = document.getElementById('instrument-list');
const portfolioListMini = document.getElementById('portfolio-list-mini');
const tradesList = document.getElementById('trades-list');
const orderForm = document.getElementById('order-form');
const navLinks = document.querySelectorAll('.nav-links li');
const tabContents = document.querySelectorAll('.tab-content');
const apiConsole = document.getElementById('api-console');

// --- Initialization ---
document.addEventListener('DOMContentLoaded', () => {
    refreshData();
    // We'll rely on SSE for most updates, but keep a slow sync for safety
    setInterval(refreshData, 30000);
});

async function refreshData() {
    await fetchInstruments();
    await fetchPortfolio();
    await fetchTrades();
    updateDashboardStats();

    // Start SSE stream if not already active
    listenToEvents();
}

function getHeaders() {
    return {
        'Content-Type': 'application/json',
        'X-API-KEY': API_KEY
    };
}

// --- API Functions ---
async function fetchInstruments() {
    try {
        const resp = await fetch(`${API_BASE}/instruments`, { headers: getHeaders() });
        const data = await resp.json();
        data.forEach(i => symbolPrices[i.symbol] = i.lastTradedPrice);
        renderInstruments(data);
        populateAssetDropdown(data);
    } catch (err) {
        console.error("Failed to fetch instruments:", err);
    }
}

async function fetchPortfolio() {
    try {
        const resp = await fetch(`${API_BASE}/portfolio`, { headers: getHeaders() });
        const data = await resp.json();
        renderPortfolioMini(data);
        updateWalletBalance(data);
    } catch (err) {
        console.error("Failed to fetch portfolio:", err);
    }
}

async function fetchTrades() {
    try {
        const resp = await fetch(`${API_BASE}/trades`, { headers: getHeaders() });
        const data = await resp.json();
        renderTrades(data);
    } catch (err) {
        console.error("Failed to fetch trades:", err);
    }
}

async function placeOrder(e) {
    e.preventDefault();
    const symbol = document.getElementById('order-symbol').value;
    const qty = parseInt(document.getElementById('order-qty').value);
    const style = document.getElementById('order-style').value;
    const price = document.getElementById('order-price').value;
    const side = document.querySelector('input[name="order-side"]:checked').value;

    if (!symbol) return showToast("Please select an asset first", "error");

    const payload = {
        symbol: symbol,
        type: side,
        style: style,
        quantity: qty,
        price: style === "LIMIT" ? parseFloat(price) : null
    };

    logToConsole("POST /api/v1/orders", payload);

    try {
        const resp = await fetch(`${API_BASE}/orders`, {
            method: 'POST',
            headers: getHeaders(),
            body: JSON.stringify(payload)
        });
        const data = await resp.json();

        logToConsole(`Response: ${resp.status}`, data);

        if (resp.ok) {
            showToast(`API Response: ${data.status}`, "success");
            refreshData();
        } else {
            showToast(data.error || "Execution failed", "error");
        }
    } catch (err) {
        showToast("Gateway connection lost", "error");
        logToConsole("Error", { message: "Failed to connect to backend server" });
    }
}

// --- Rendering ---
function renderInstruments(instruments) {
    instrumentList.innerHTML = instruments.map(inst => `
        <tr data-symbol="${inst.symbol}">
            <td><strong>${inst.symbol}</strong></td>
            <td><span class="badge">${inst.exchange}</span></td>
            <td><span style="color: var(--text-muted); font-size: 0.85rem;">${inst.instrumentType}</span></td>
            <td class="price-val">$${inst.lastTradedPrice.toFixed(2)}</td>
            <td>
                <button class="btn-trade" onclick="selectAsset('${inst.symbol}', ${inst.lastTradedPrice})">
                    Select
                </button>
            </td>
        </tr>
    `).join('');
}

function renderPortfolioMini(portfolio) {
    portfolioListMini.innerHTML = portfolio.slice(0, 5).map(item => {
        const currentPrice = symbolPrices[item.symbol] || item.averagePrice;
        const gain = (currentPrice - item.averagePrice) * item.quantity;
        return `
            <tr>
                <td><strong>${item.symbol}</strong></td>
                <td>${item.quantity}</td>
                <td class="price-val">$${item.currentValue.toFixed(2)}</td>
                <td class="${gain >= 0 ? 'up-trend' : 'down-trend'}">
                    ${gain >= 0 ? '+' : ''}$${gain.toFixed(2)}
                </td>
            </tr>
        `;
    }).join('');
}

function populateAssetDropdown(instruments) {
    const dropdown = document.getElementById('order-symbol');
    if (!dropdown) return;
    const currentVal = dropdown.value;
    dropdown.innerHTML = '<option value="" disabled selected>Select an instrument...</option>' +
        instruments.map(inst => `<option value="${inst.symbol}">${inst.symbol}</option>`).join('');
    if (currentVal) dropdown.value = currentVal;
}

function renderTrades(trades) {
    tradesList.innerHTML = trades.map(t => `
        <tr>
            <td><code style="color: var(--primary); font-size: 0.8rem;">${t.orderId}</code></td>
            <td><strong>${t.symbol}</strong></td>
            <td><span style="color: ${t.type === 'BUY' ? 'var(--accent-buy)' : 'var(--accent-sell)'}; font-weight: 700;">${t.type}</span></td>
            <td>${t.quantity}</td>
            <td>$${t.price.toFixed(2)}</td>
            <td><span style="color: var(--text-muted); font-size: 0.85rem;">${t.time}</span></td>
        </tr>
    `).join('');
}

function updateWalletBalance(portfolio) {
    const totalCurrentVal = portfolio.reduce((a, b) => a + b.currentValue, 0);
    const totalCost = portfolio.reduce((a, b) => a + (b.quantity * b.averagePrice), 0);
    const profitLoss = totalCurrentVal - totalCost;
    document.getElementById('wallet-balance').innerText = `$${(50000 + profitLoss).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}

let eventSource = null;
function listenToEvents() {
    if (eventSource) return;

    console.log("Connecting to API Stream...");
    eventSource = new EventSource(`${API_BASE}/stream`);

    eventSource.onmessage = (event) => {
        const data = JSON.parse(event.data);
        console.log("Real-time Update:", data);

        if (data.type === "ORDER_UPDATE") {
            showToast(`Order Updated: ${data.symbol} is ${data.status}`);
            refreshData(); // Fast refresh on order change
        }
    };

    eventSource.onerror = (err) => {
        console.error("Stream connection failed:", err);
        eventSource.close();
        eventSource = null;
        // Retry in 5 seconds
        setTimeout(listenToEvents, 5000);
    };
}

function updateDashboardStats() {
    fetch(`${API_BASE}/trades`, { headers: getHeaders() }).then(r => r.json()).then(data => {
        const count = document.getElementById('stat-total-orders');
        if (count) count.innerText = data.length;
    });
}

// --- Utilities ---
window.selectAsset = function (symbol, price) {
    // Switch to Playground tab
    document.querySelector('[data-tab="playground"]').click();

    setTimeout(() => {
        const dropdown = document.getElementById('order-symbol');
        if (dropdown) dropdown.value = symbol;
        const priceInput = document.getElementById('order-price');
        if (priceInput) priceInput.value = price;
        showToast(`Asset loaded in Playground: ${symbol}`);
    }, 100);
};

window.copyText = function (text) {
    navigator.clipboard.writeText(text);
    showToast("Copied to clipboard!");
};

window.clearConsole = function () {
    apiConsole.innerHTML = '<pre><code class="json">// Console cleared...</code></pre>';
};

function logToConsole(header, data) {
    const timestamp = new Date().toLocaleTimeString();
    const entry = document.createElement('div');
    entry.style.marginTop = '1rem';
    entry.innerHTML = `
        <div style="color: var(--text-muted); font-size: 0.75rem;">[${timestamp}] ${header}</div>
        <pre><code class="json">${JSON.stringify(data, null, 2)}</code></pre>
    `;
    apiConsole.appendChild(entry);
    apiConsole.scrollTop = apiConsole.scrollHeight;
}

function showToast(msg, type = "success") {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.style.cssText = `
        padding: 1rem 1.5rem;
        background: #2d3748;
        color: white;
        border-left: 4px solid ${type === 'success' ? '#48bb78' : '#f56565'};
        border-radius: 8px;
        margin-bottom: 0.5rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    `;
    toast.innerText = msg;
    document.getElementById('toast-container').appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}

// --- Navigation & Listeners ---
navLinks.forEach(link => {
    link.addEventListener('click', () => {
        const tab = link.dataset.tab;
        navLinks.forEach(l => l.classList.remove('active'));
        link.classList.add('active');
        tabContents.forEach(c => c.style.display = (c.id === `tab-${tab}` ? "block" : "none"));

        document.getElementById('breadcrumb-current').innerText = tab.charAt(0).toUpperCase() + tab.slice(1);
    });
});

document.getElementById('order-style').addEventListener('change', (e) => {
    document.getElementById('limit-price-group').style.display = e.target.value === "LIMIT" ? "block" : "none";
});

orderForm.addEventListener('submit', placeOrder);
