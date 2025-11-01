// Scholar ng Bayan Main JavaScript File

// Utility Functions
const ScholarApp = {
    // Initialize application
    init: function() {
        this.setupEventListeners();
        this.initializeComponents();
        this.setupServiceWorker();
    },

    // Setup global event listeners
    setupEventListeners: function() {
        // Auto-dismiss alerts
        this.setupAutoDismissAlerts();
        
        // Form validation enhancements
        this.enhanceFormValidation();
        
        // Quick action cards
        this.setupQuickActionCards();
        
        // Dark mode toggle
        this.setupDarkModeToggle();
    },

    // Initialize components
    initializeComponents: function() {
        // Initialize tooltips
        this.initializeTooltips();
        
        // Initialize popovers
        this.initializePopovers();
        
        // Initialize file upload previews
        this.initializeFileUploads();
    },

    // Setup service worker for PWA
    setupServiceWorker: function() {
        if ('serviceWorker' in navigator) {
            navigator.serviceWorker.register('/static/sw.js')
                .then(registration => {
                    console.log('SW registered: ', registration);
                })
                .catch(registrationError => {
                    console.log('SW registration failed: ', registrationError);
                });
        }
    },

    // Auto-dismiss alerts after 5 seconds
    setupAutoDismissAlerts: function() {
        const alerts = document.querySelectorAll('.alert');
        alerts.forEach(alert => {
            setTimeout(() => {
                if (alert) {
                    const bsAlert = new bootstrap.Alert(alert);
                    bsAlert.close();
                }
            }, 5000);
        });
    },

    // Enhance form validation with custom styles
    enhanceFormValidation: function() {
        const forms = document.querySelectorAll('form');
        forms.forEach(form => {
            form.addEventListener('submit', function(e) {
                if (!this.checkValidity()) {
                    e.preventDefault();
                    e.stopPropagation();
                }
                this.classList.add('was-validated');
            });
        });
    },

    // Setup quick action cards
    setupQuickActionCards: function() {
        const quickActionCards = document.querySelectorAll('.quick-action-card');
        quickActionCards.forEach(card => {
            card.addEventListener('click', function() {
                const url = this.getAttribute('data-url');
                if (url) {
                    window.location.href = url;
                }
            });
        });
    },

    // Dark mode toggle functionality
    setupDarkModeToggle: function() {
        const darkModeToggle = document.getElementById('darkModeToggle');
        if (!darkModeToggle) return;

        const htmlElement = document.documentElement;
        
        // Check for saved theme or prefer-color-scheme
        const savedTheme = localStorage.getItem('theme');
        const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
        
        let currentTheme = savedTheme || (systemPrefersDark ? 'dark' : 'light');
        htmlElement.setAttribute('data-bs-theme', currentTheme);
        this.updateDarkModeIcon(currentTheme);
        
        darkModeToggle.addEventListener('click', () => {
            currentTheme = currentTheme === 'light' ? 'dark' : 'light';
            htmlElement.setAttribute('data-bs-theme', currentTheme);
            localStorage.setItem('theme', currentTheme);
            this.updateDarkModeIcon(currentTheme);
        });
    },

    // Update dark mode icon
    updateDarkModeIcon: function(theme) {
        const darkModeToggle = document.getElementById('darkModeToggle');
        if (!darkModeToggle) return;

        const icon = darkModeToggle.querySelector('i');
        if (theme === 'dark') {
            icon.className = 'fas fa-sun';
            darkModeToggle.classList.remove('btn-outline-light');
            darkModeToggle.classList.add('btn-warning');
        } else {
            icon.className = 'fas fa-moon';
            darkModeToggle.classList.remove('btn-warning');
            darkModeToggle.classList.add('btn-outline-light');
        }
    },

    // Initialize Bootstrap tooltips
    initializeTooltips: function() {
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(function(tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    },

    // Initialize Bootstrap popovers
    initializePopovers: function() {
        const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
        popoverTriggerList.map(function(popoverTriggerEl) {
            return new bootstrap.Popover(popoverTriggerEl);
        });
    },

    // Initialize file upload previews
    initializeFileUploads: function() {
        const fileInputs = document.querySelectorAll('input[type="file"]');
        fileInputs.forEach(input => {
            input.addEventListener('change', function(e) {
                const files = e.target.files;
                const previewContainer = this.parentNode.querySelector('.file-preview');
                
                if (!previewContainer) return;
                
                previewContainer.innerHTML = '';
                
                for (let file of files) {
                    const fileElement = document.createElement('div');
                    fileElement.className = 'file-preview-item';
                    fileElement.innerHTML = `
                        <i class="fas fa-file"></i>
                        <span>${file.name}</span>
                        <small>(${this.formatFileSize(file.size)})</small>
                    `;
                    previewContainer.appendChild(fileElement);
                }
            });
        });
    },

    // Format file size
    formatFileSize: function(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    },

    // Show loading spinner
    showLoading: function(element) {
        element.innerHTML = '<div class="loading-spinner"></div>';
        element.disabled = true;
    },

    // Hide loading spinner
    hideLoading: function(element, originalContent) {
        element.innerHTML = originalContent;
        element.disabled = false;
    },

    // AJAX helper function
    ajax: function(url, options = {}) {
        const defaults = {
            method: 'GET',
            data: null,
            headers: {
                'Content-Type': 'application/json'
            }
        };

        const config = { ...defaults, ...options };

        return fetch(url, {
            method: config.method,
            headers: config.headers,
            body: config.data ? JSON.stringify(config.data) : null
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.json();
        });
    },

    // Debounce function for search inputs
    debounce: function(func, wait, immediate) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                timeout = null;
                if (!immediate) func(...args);
            };
            const callNow = immediate && !timeout;
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
            if (callNow) func(...args);
        };
    },

    // Local storage helper
    storage: {
        set: function(key, value) {
            try {
                localStorage.setItem(key, JSON.stringify(value));
                return true;
            } catch (e) {
                console.error('LocalStorage set error:', e);
                return false;
            }
        },

        get: function(key) {
            try {
                const item = localStorage.getItem(key);
                return item ? JSON.parse(item) : null;
            } catch (e) {
                console.error('LocalStorage get error:', e);
                return null;
            }
        },

        remove: function(key) {
            try {
                localStorage.removeItem(key);
                return true;
            } catch (e) {
                console.error('LocalStorage remove error:', e);
                return false;
            }
        }
    },

    // Notification system
    notify: function(message, type = 'info', duration = 5000) {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
        notification.style.cssText = `
            top: 20px;
            right: 20px;
            z-index: 9999;
            min-width: 300px;
            max-width: 500px;
        `;
        
        notification.innerHTML = `
            <i class="fas fa-${this.getNotificationIcon(type)} me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;

        document.body.appendChild(notification);

        // Auto remove after duration
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, duration);
    },

    // Get notification icon based on type
    getNotificationIcon: function(type) {
        const icons = {
            'success': 'check-circle',
            'danger': 'exclamation-triangle',
            'warning': 'exclamation-triangle',
            'info': 'info-circle'
        };
        return icons[type] || 'info-circle';
    },

    // Password strength checker
    checkPasswordStrength: function(password) {
        let strength = 0;
        let feedback = [];

        // Length check
        if (password.length >= 8) strength += 1;
        else feedback.push('At least 8 characters');

        // Uppercase check
        if (/[A-Z]/.test(password)) strength += 1;
        else feedback.push('One uppercase letter');

        // Lowercase check
        if (/[a-z]/.test(password)) strength += 1;
        else feedback.push('One lowercase letter');

        // Number check
        if (/[0-9]/.test(password)) strength += 1;
        else feedback.push('One number');

        // Special character check
        if (/[^A-Za-z0-9]/.test(password)) strength += 1;
        else feedback.push('One special character');

        return {
            strength: strength,
            maxStrength: 5,
            feedback: feedback
        };
    },

    // Format date
    formatDate: function(date, format = 'medium') {
        const dateObj = new Date(date);
        const options = {
            short: { year: 'numeric', month: 'short', day: 'numeric' },
            medium: { year: 'numeric', month: 'long', day: 'numeric' },
            long: { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' }
        };

        return dateObj.toLocaleDateString('en-US', options[format] || options.medium);
    },

    // Format currency
    formatCurrency: function(amount, currency = 'PHP') {
        return new Intl.NumberFormat('en-PH', {
            style: 'currency',
            currency: currency
        }).format(amount);
    },

    // Scroll to element
    scrollTo: function(element, offset = 0) {
        const elementPosition = element.getBoundingClientRect().top + window.pageYOffset;
        const offsetPosition = elementPosition - offset;

        window.scrollTo({
            top: offsetPosition,
            behavior: 'smooth'
        });
    },

    // Copy to clipboard
    copyToClipboard: function(text) {
        return navigator.clipboard.writeText(text)
            .then(() => this.notify('Copied to clipboard!', 'success'))
            .catch(err => this.notify('Failed to copy!', 'danger'));
    }
};

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    ScholarApp.init();
});

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ScholarApp;
}
