// Auto-redirect logic based on authentication state

(function() {
    const currentPath = window.location.pathname;
    const isAuthenticated = !!localStorage.getItem('authToken');
    
    // Redirect logic
    if (currentPath === '/' || currentPath === '') {
        // Root - redirect based on auth
        if (isAuthenticated) {
            window.location.href = '/dashboard';
        } else {
            window.location.href = '/login';
        }
    } else if (currentPath === '/login' || currentPath === '/register') {
        // Already authenticated - redirect to dashboard
        if (isAuthenticated) {
            window.location.href = '/dashboard';
        }
    } else if (currentPath === '/dashboard' || 
               currentPath === '/equipment' || 
               currentPath === '/schedules' || 
               currentPath === '/alerts' || 
               currentPath === '/settings') {
        // Protected pages - require auth
        if (!isAuthenticated) {
            window.location.href = '/login';
        }
    }
})();
