const API_URL = "/dashboard/metrics";

let orderChart = null;
let inventoryChart = null;

// PRODUCT IMAGES
const PRODUCT_IMAGES = {
    "laptop": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=150&h=150&fit=crop",
    "smartphone": "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=150&h=150&fit=crop",
    "headphones": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=150&h=150&fit=crop",

    "hp pavilion laptop": "https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=150&h=150&fit=crop",
    "samsung galaxy smartphone": "https://images.unsplash.com/photo-1592899677977-9c10ca588bbd?w=150&h=150&fit=crop",
    "sony wireless headphones": "https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=150&h=150&fit=crop",

    "apple smartwatch": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=150&h=150&fit=crop",
    "logitech wireless mouse": "https://images.unsplash.com/photo-1527814050087-3793815479db?w=150&h=150&fit=crop",
    "mechanical gaming keyboard": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=150&h=150&fit=crop",
    "dell full hd monitor": "https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=150&h=150&fit=crop",
    "sandisk 128gb usb drive": "https://images.unsplash.com/photo-1531492746076-161ca9bcad58?w=150&h=150&fit=crop",
    "jbl bluetooth speaker": "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=150&h=150&fit=crop",
    "logitech hd webcam": "https://images.unsplash.com/photo-1587826080692-f439cd0b70da?w=150&h=150&fit=crop",
    "samsung android tablet": "https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=150&h=150&fit=crop",
    "tp-link wifi router": "https://images.unsplash.com/photo-1606904825846-647eb07f5be2?w=150&h=150&fit=crop",
    "oneplus earbuds": "https://images.unsplash.com/photo-1606220945770-b5b6c2c55bf1?w=150&h=150&fit=crop",
    "portable ssd 1tb": "https://images.unsplash.com/photo-1597872200969-2b65d56bd16b?w=150&h=150&fit=crop"
};

function getProductImage(name) {
    const product = String(name || "").trim().toLowerCase();
    return PRODUCT_IMAGES[product] || "";
}

// HIDE AMBRANE FROM DASHBOARD
function isVisibleProduct(product) {
    return !String(product?.name || "")
        .trim()
        .toLowerCase()
        .includes("ambrane power bank");
}

const $ = id => document.getElementById(id);

// FORMAT CURRENCY
function formatCurrency(value) {
    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR",
        maximumFractionDigits: 0
    }).format(Number(value) || 0);
}

// FORMAT NUMBERS
function formatNumber(value) {
    return Number(value || 0).toLocaleString("en-IN");
}

// HTML SECURITY
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}

// SERVICE STATUS
function setServiceStatus(name, status, state = "good") {
    const statusElement = $(name + "-status");
    const dotElement = $(name + "-dot");

    if (!statusElement || !dotElement) return;

    statusElement.textContent = status;
    dotElement.className = "status-dot " + state;
}

// CHART INITIALIZATION
function initializeCharts() {
    if (typeof Chart === "undefined") {
        console.error("Chart.js could not be loaded.");
        return;
    }

    const orderCanvas = $("orderChart");
    const inventoryCanvas = $("inventoryChart");

    if (!orderCanvas || !inventoryCanvas) return;

    Chart.defaults.font.family = "Inter, sans-serif";
    Chart.defaults.color = "#687795";

    orderChart = new Chart(orderCanvas, {
        type: "doughnut",
        data: {
            labels: ["Completed", "Processing", "Other"],
            datasets: [{
                data: [0, 0, 0],
                backgroundColor: ["#16a875", "#ed982c", "#2878e5"],
                borderWidth: 0,
                hoverOffset: 7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: "72%",
            plugins: {
                legend: {
                    display: true,
                    position: "bottom",
                    labels: {
                        usePointStyle: true,
                        pointStyle: "circle",
                        padding: 17,
                        boxWidth: 9,
                        font: {
                            size: 10,
                            weight: "500"
                        }
                    }
                },
                tooltip: { enabled: true }
            }
        }
    });

    inventoryChart = new Chart(inventoryCanvas, {
        type: "bar",
        data: {
            labels: [],
            datasets: [{
                label: "Available Stock",
                data: [],
                backgroundColor: "#2878e5",
                borderRadius: 6,
                maxBarThickness: 32,
                barPercentage: 0.7,
                categoryPercentage: 0.75
            }]
        },
        options: {
            indexAxis: "y",
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: { enabled: true }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    grid: { color: "#edf1f6" },
                    ticks: {
                        precision: 0,
                        font: { size: 10 }
                    }
                },
                y: {
                    grid: { display: false },
                    ticks: {
                        font: { size: 10 }
                    }
                }
            }
        }
    });
}

// UPDATE ORDER CHART
function updateOrderChart(orders) {
    if (!orderChart) return;

    const completed = Number(orders.completed) || 0;
    const processing = Number(orders.processing) || 0;
    const total = Number(orders.total) || 0;

    const other = Math.max(0, total - completed - processing);

    orderChart.data.datasets[0].data = [
        completed,
        processing,
        other
    ];

    orderChart.update("none");
}

// UPDATE INVENTORY CHART
function updateInventoryChart(products) {
    if (!inventoryChart) return;

    const validProducts = Array.isArray(products)
        ? products.filter(isVisibleProduct)
        : [];

    inventoryChart.data.labels = validProducts.map(product => product.name);

    inventoryChart.data.datasets[0].data = validProducts.map(
        product => Number(product.stock) || 0
    );

    inventoryChart.update("none");
}

// RENDER INVENTORY TABLE
function renderInventory(products, lowStock) {
    const body = $("inventory-body");

    const visibleProducts = Array.isArray(products)
        ? products.filter(isVisibleProduct)
        : [];

    const visibleLowStock = Array.isArray(lowStock)
        ? lowStock.filter(isVisibleProduct)
        : [];

    if (visibleProducts.length === 0) {
        body.innerHTML = `
            <tr>
                <td colspan="5" class="empty-state">
                    No products found.
                </td>
            </tr>
        `;

        $("product-result-count").textContent = "0 products";
        $("low-stock-count").textContent = "No inventory data";
        return;
    }

    body.innerHTML = visibleProducts.map(product => {
        const stock = Number(product.stock) || 0;
        const image = getProductImage(product.name);

        let status = "IN STOCK";
        let statusClass = "in-stock";

        if (stock <= 0) {
            status = "OUT OF STOCK";
            statusClass = "out-of-stock";
        } else if (stock <= 5) {
            status = "LOW STOCK";
            statusClass = "low-stock";
        }

        const imageHTML = image
            ? `
                <img
                    class="product-image"
                    src="${image}"
                    alt="${escapeHTML(product.name)}"
                    loading="lazy"
                    onerror="this.style.display='none'; this.nextElementSibling.style.display='grid';"
                >
                <div class="product-placeholder" style="display:none;">
                    ${escapeHTML(
                        String(product.name || "?").charAt(0).toUpperCase()
                    )}
                </div>
            `
            : `
                <div class="product-placeholder">
                    ${escapeHTML(
                        String(product.name || "?").charAt(0).toUpperCase()
                    )}
                </div>
            `;

        return `
            <tr>
                <td class="product-cell">
                    <strong>${escapeHTML(product.name)}</strong>
                </td>
                <td>${imageHTML}</td>
                <td>${formatCurrency(product.price)}</td>
                <td>${formatNumber(stock)}</td>
                <td>
                    <span class="status-pill ${statusClass}">
                        ${status}
                    </span>
                </td>
            </tr>
        `;
    }).join("");

    $("product-result-count").textContent =
        `${visibleProducts.length} products`;

    $("low-stock-count").textContent =
        visibleLowStock.length
            ? `${visibleLowStock.length} products need stock attention`
            : "All products have sufficient stock";
}

// RENDER RECENT ORDERS
function renderOrders(orders) {
    const body = $("orders-body");

    if (!Array.isArray(orders) || orders.length === 0) {
        body.innerHTML = `
            <tr>
                <td colspan="4" class="empty-state">
                    No orders found.
                </td>
            </tr>
        `;

        $("order-result-count").textContent = "0 orders";
        return;
    }

    body.innerHTML = orders.map(order => {
        const status = String(order.status || "UNKNOWN").toUpperCase();

        const allowedStatuses = [
            "COMPLETED",
            "PROCESSING",
            "PLACED",
            "FAILED",
            "OFFLINE"
        ];

        const statusClass = allowedStatuses.includes(status)
            ? status.toLowerCase()
            : "placed";

        return `
            <tr>
                <td>
                    <strong>
                        #${escapeHTML(
                            String(order.order_id || "").slice(0, 8)
                        )}
                    </strong>
                </td>
                <td>
                    Customer #${escapeHTML(order.customer_id)}
                </td>
                <td>
                    <strong>
                        ${formatCurrency(order.total_amount)}
                    </strong>
                </td>
                <td>
                    <span class="status-pill ${statusClass}">
                        ${escapeHTML(status)}
                    </span>
                </td>
            </tr>
        `;
    }).join("");

    $("order-result-count").textContent = `${orders.length} orders`;
}

// UPDATE LAST REFRESH TIME
function updateDashboardTime() {
    $("last-updated").textContent =
        "Updated: " +
        new Date().toLocaleTimeString("en-IN", {
            hour: "numeric",
            minute: "2-digit",
            second: "2-digit"
        });
}

// MAIN DASHBOARD FUNCTION
async function loadDashboard() {
    const refreshButton = $("refresh-button");

    refreshButton.disabled = true;
    refreshButton.style.opacity = "0.6";

    try {
        const response = await fetch(API_URL, {
            method: "GET",
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error(`Dashboard API error: ${response.status}`);
        }

        const data = await response.json();

        const orders = data.orders || {};
        const inventory = data.inventory || {};
        const worker = data.worker || {};

        const products = Array.isArray(inventory.products)
            ? inventory.products.filter(isVisibleProduct)
            : [];

        const recentOrders = data.recent_orders || [];

        const lowStock = Array.isArray(inventory.low_stock)
            ? inventory.low_stock.filter(isVisibleProduct)
            : [];

        // KPI CARDS
        $("total-orders").textContent = formatNumber(orders.total);
        $("completed-orders").textContent = formatNumber(orders.completed);
        $("processing-orders").textContent = formatNumber(orders.processing);

        const visibleTotalStock = products.reduce(
            (total, product) => total + (Number(product.stock) || 0),
            0
        );

        $("total-stock").textContent = formatNumber(visibleTotalStock);

        $("product-count").textContent =
            `Across ${formatNumber(products.length)} products`;

        // API SERVICE
        const apiHealthy = data.api?.status === "healthy";

        setServiceStatus(
            "api",
            apiHealthy ? "Healthy" : "Unhealthy",
            apiHealthy ? "good" : "offline"
        );

        $("api-extra").textContent = apiHealthy ? "Online" : "Offline";

        // ORDER WORKER
        const workerStatus =
            String(worker.status || "OFFLINE").toUpperCase();

        const workerHealthy = [
            "RUNNING",
            "ONLINE",
            "ACTIVE",
            "HEALTHY"
        ].includes(workerStatus);

        const workerState = workerHealthy
            ? "good"
            : workerStatus === "DEGRADED"
                ? "warning"
                : "offline";

        setServiceStatus("worker", workerStatus, workerState);

        $("worker-extra").textContent =
            workerHealthy ? "Active" : "Offline";

        // INVENTORY MONITOR
        const inventoryHealthy = lowStock.length === 0;

        setServiceStatus(
            "inventory",
            inventoryHealthy ? "Healthy" : "Attention Required",
            inventoryHealthy ? "good" : "warning"
        );

        // UPDATE CHARTS
        updateOrderChart(orders);
        updateInventoryChart(products);

        // UPDATE TABLES
        renderInventory(products, lowStock);
        renderOrders(recentOrders);

        // SYSTEM MONITOR
        const systemHealthy = apiHealthy && workerHealthy;

        $("sidebar-system-text").textContent =
            systemHealthy
                ? "All systems operational"
                : "Service attention required";

        $("footer-system-status").textContent =
            systemHealthy
                ? "All Systems Online"
                : "System Attention Required";

        $("footer-system-status").style.color =
            systemHealthy ? "#16e48a" : "#ffc15c";

        updateDashboardTime();

    } catch (error) {
        console.error("QuickCart dashboard error:", error);

        setServiceStatus("api", "Connection Failed", "offline");
        setServiceStatus("worker", "Unverified", "warning");
        setServiceStatus("inventory", "Unverified", "warning");

        $("sidebar-system-text").textContent =
            "Connection unavailable";

        $("footer-system-status").textContent = "Connection Error";
        $("last-updated").textContent = "Unable to refresh data";

    } finally {
        refreshButton.disabled = false;
        refreshButton.style.opacity = "1";
    }
}

// MANUAL REFRESH
$("refresh-button").addEventListener("click", loadDashboard);

// START DASHBOARD
initializeCharts();
loadDashboard();

// AUTOMATIC REFRESH EVERY 5 SECONDS
setInterval(loadDashboard, 5000);