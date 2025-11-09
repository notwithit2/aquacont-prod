// AquaCont Modern Web Application

class AquaContApp {
    constructor() {
        this.apiBase = '/api/v1';
        this.refreshInterval = 30000; // 30 seconds
        this.theme = localStorage.getItem('theme') || 'light';
        this.temperatureUnit = localStorage.getItem('temperatureUnit') || 'celsius';
        this.init();
    }

    init() {
        this.applyTheme();
        this.setupEventListeners();
        this.checkAuth();
        this.loadDashboard();
        this.startAutoRefresh();
    }
    
    // Authentication Check
    checkAuth() {
        const token = localStorage.getItem('authToken');
        const authLinks = document.getElementById('auth-links');
        const userMenu = document.getElementById('user-menu');
        
        if (token && authLinks && userMenu) {
            authLinks.style.display = 'none';
            userMenu.style.display = 'flex';
        }
    }

    // Theme Management
    applyTheme() {
        document.documentElement.setAttribute('data-theme', this.theme);
        const themeIcon = document.getElementById('theme-icon');
        if (themeIcon) {
            themeIcon.textContent = this.theme === 'dark' ? '☀️' : '🌙';
        }
    }

    toggleTheme() {
        this.theme = this.theme === 'light' ? 'dark' : 'light';
        localStorage.setItem('theme', this.theme);
        this.applyTheme();
    }

    // Temperature Unit Management
    setTemperatureUnit(unit) {
        this.temperatureUnit = unit;
        localStorage.setItem('temperatureUnit', unit);
        
        // Dispatch custom event for other components to listen to
        window.dispatchEvent(new CustomEvent('temperatureUnitChanged', { detail: { unit } }));
        
        // Trigger a refresh to update all temperature displays
        this.loadSensorData();
    }

    getTemperatureUnit() {
        return this.temperatureUnit;
    }

    convertTemperature(celsius) {
        if (this.temperatureUnit === 'fahrenheit') {
            return (celsius * 9/5) + 32;
        }
        return celsius;
    }

    getTemperatureSymbol() {
        return this.temperatureUnit === 'fahrenheit' ? '°F' : '°C';
    }

    // Event Listeners
    setupEventListeners() {
        const themeToggle = document.getElementById('theme-toggle');
        if (themeToggle) {
            themeToggle.addEventListener('click', () => this.toggleTheme());
        }

        // Refresh button
        const refreshBtn = document.getElementById('refresh-btn');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', () => this.loadDashboard());
        }
    }

    // API Calls
    async fetchAPI(endpoint) {
        try {
            const response = await fetch(`${this.apiBase}${endpoint}`);
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            this.showNotification('Error fetching data', 'error');
            return null;
        }
    }

    async postAPI(endpoint, data) {
        try {
            const response = await fetch(`${this.apiBase}${endpoint}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            this.showNotification('Error sending data', 'error');
            return null;
        }
    }

    // Dashboard
    async loadDashboard() {
        this.showLoading(true);
        await Promise.all([
            this.loadSensorData(),
            this.loadEquipment(),
            this.loadAlerts()
        ]);
        this.showLoading(false);
    }

    async loadSensorData() {
        const data = await this.fetchAPI('/sensors/current');
        if (data) {
            // Convert temperature based on user preference
            const tempValue = this.convertTemperature(data.temperature);
            const tempUnit = this.getTemperatureSymbol();
            const tempMin = this.convertTemperature(22);
            const tempMax = this.convertTemperature(28);
            
            this.updateSensorDisplay('temperature', tempValue, tempUnit, this.getSensorStatus(data.temperature, 22, 28));
            this.updateSensorDisplay('ph', data.ph, 'pH', this.getSensorStatus(data.ph, 6.5, 8.0));
            this.updateSensorDisplay('oxygen', data.oxygen, 'mg/L', this.getSensorStatus(data.oxygen, 6, 12));
            this.updateSensorDisplay('orp', data.orp, 'mV', this.getSensorStatus(data.orp, 300, 400));
            this.updateSensorDisplay('water_level', data.water_level, '%', this.getSensorStatus(data.water_level, 70, 100));
            
            // Update last update time
            const lastUpdate = document.getElementById('last-update');
            if (lastUpdate) {
                lastUpdate.textContent = `Last updated: ${new Date().toLocaleTimeString()}`;
            }
        }
    }

    updateSensorDisplay(id, value, unit, status) {
        const valueEl = document.getElementById(`${id}-value`);
        const unitEl = document.getElementById(`${id}-unit`);
        const statusEl = document.getElementById(`${id}-status`);
        
        if (valueEl) {
            valueEl.textContent = value.toFixed(1);
        }
        
        if (unitEl && unit) {
            unitEl.textContent = unit;
        }
        
        if (statusEl) {
            statusEl.className = `sensor-status ${status}`;
            statusEl.textContent = status.charAt(0).toUpperCase() + status.slice(1);
        }
    }

    getSensorStatus(value, min, max) {
        if (value < min || value > max) return 'error';
        if (value < min * 1.1 || value > max * 0.9) return 'warning';
        return 'normal';
    }

    async loadEquipment() {
        const equipment = await this.fetchAPI('/equipment');
        if (equipment && Array.isArray(equipment)) {
            this.renderEquipment(equipment);
        }
    }

    renderEquipment(equipment) {
        const container = document.getElementById('equipment-list');
        if (!container) return;

        container.innerHTML = equipment.map(item => `
            <div class="card">
                <div class="flex items-center justify-between">
                    <div>
                        <h3 class="font-semibold">${item.name}</h3>
                        <p class="text-sm text-secondary">${item.type}</p>
                    </div>
                    <button 
                        class="btn btn-sm ${item.is_active ? 'btn-success' : 'btn-secondary'}"
                        onclick="app.toggleEquipment(${item.id}, ${!item.is_active})"
                    >
                        ${item.is_active ? 'ON' : 'OFF'}
                    </button>
                </div>
            </div>
        `).join('');
    }

    async toggleEquipment(id, state) {
        const result = await this.postAPI(`/equipment/${id}/control`, {
            action: state ? 'on' : 'off'
        });
        
        if (result) {
            this.showNotification(`Equipment ${state ? 'turned on' : 'turned off'}`, 'success');
            this.loadEquipment();
        }
    }

    async loadAlerts() {
        const alerts = await this.fetchAPI('/alerts?unread_only=true');
        if (alerts && Array.isArray(alerts)) {
            this.renderAlerts(alerts);
        }
    }

    renderAlerts(alerts) {
        const container = document.getElementById('alerts-list');
        if (!container) return;

        if (alerts.length === 0) {
            container.innerHTML = '<p class="text-secondary">No active alerts</p>';
            return;
        }

        container.innerHTML = alerts.slice(0, 5).map(alert => `
            <div class="alert alert-${alert.type}">
                <div class="flex-1">
                    <p class="font-medium">${alert.message}</p>
                    <p class="text-xs mt-1">${new Date(alert.created_at).toLocaleString()}</p>
                </div>
                <button 
                    class="btn btn-sm"
                    onclick="app.markAlertRead(${alert.id})"
                >
                    ✓
                </button>
            </div>
        `).join('');
    }

    async markAlertRead(id) {
        const result = await this.fetchAPI(`/alerts/${id}/read`, { method: 'PUT' });
        if (result) {
            this.loadAlerts();
        }
    }

    // Auto Refresh
    startAutoRefresh() {
        setInterval(() => {
            this.loadDashboard();
        }, this.refreshInterval);
    }

    // UI Helpers
    showLoading(show) {
        const loader = document.getElementById('loading');
        if (loader) {
            loader.style.display = show ? 'block' : 'none';
        }
    }

    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `alert alert-${type}`;
        notification.textContent = message;
        notification.style.position = 'fixed';
        notification.style.top = '1rem';
        notification.style.right = '1rem';
        notification.style.zIndex = '1000';
        notification.style.minWidth = '300px';
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }
}

// Initialize app when DOM is ready
let app;
document.addEventListener('DOMContentLoaded', () => {
    app = new AquaContApp();
});
