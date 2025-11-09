// Authentication utilities

function logout() {
    if (!confirm('Are you sure you want to logout?')) return;
    
    // Clear auth token
    localStorage.removeItem('authToken');
    
    // Show notification
    if (typeof app !== 'undefined') {
        app.showNotification('Logged out successfully', 'success');
    }
    
    // Redirect to login
    setTimeout(() => {
        window.location.href = '/login';
    }, 500);
}

function getAuthToken() {
    return localStorage.getItem('authToken');
}

function isAuthenticated() {
    return !!getAuthToken();
}

function requireAuth() {
    if (!isAuthenticated()) {
        window.location.href = '/login';
        return false;
    }
    return true;
}

// Add auth header to fetch requests
function authFetch(url, options = {}) {
    const token = getAuthToken();
    
    if (token) {
        options.headers = {
            ...options.headers,
            'Authorization': `Bearer ${token}`
        };
    }
    
    return fetch(url, options);
}
