/**
 * HobbyHub - Main JavaScript File
 * Handles interactive features, animations, and user interactions
 */

// ===== DOM Ready ===== 
document.addEventListener('DOMContentLoaded', function() {
    initializeTheme();
    initializeAnimations();
    initializeTooltips();
    initializeEventListeners();
});

// ===== Theme Management =====
function initializeTheme() {
    // Check for saved theme preference or default to 'dark'
    const theme = localStorage.getItem('theme') || 'dark';
    applyTheme(theme);
}

function applyTheme(theme) {
    document.documentElement.setAttribute('data-bs-theme', theme);
    localStorage.setItem('theme', theme);
}

function toggleTheme() {
    const current = localStorage.getItem('theme') || 'dark';
    const newTheme = current === 'dark' ? 'light' : 'dark';
    applyTheme(newTheme);
}

// ===== Animations =====
function initializeAnimations() {
    // Intersecting Observer for scroll animations
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -100px 0px'
    };

    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in-up');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    // Observe all elements with animation classes
    document.querySelectorAll('.card, .post-card').forEach(el => {
        observer.observe(el);
    });
}

// ===== Bootstrap Tooltips =====
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// ===== Event Listeners =====
function initializeEventListeners() {
    // Smooth scroll links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Auto-dismiss alerts
    document.querySelectorAll('.alert').forEach(alert => {
        const instance = new bootstrap.Alert(alert);
        setTimeout(() => instance.close(), 5000);
    });

    // Form validation feedback
    initializeFormValidation();

    // Active nav link highlighting
    highlightActiveNavLink();
}

// ===== Form Validation =====
function initializeFormValidation() {
    const forms = document.querySelectorAll('.needs-validation');
    
    Array.from(forms).forEach(form => {
        form.addEventListener('submit', event => {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });

    // Real-time validation feedback
    document.querySelectorAll('.form-control, .form-select, textarea').forEach(field => {
        field.addEventListener('change', function() {
            if (this.hasAttribute('required') && !this.value.trim()) {
                this.classList.add('is-invalid');
            } else {
                this.classList.remove('is-invalid');
            }
        });
    });
}

// ===== Navigation Highlighting =====
function highlightActiveNavLink() {
    const currentPage = window.location.pathname;
    document.querySelectorAll('.nav-link').forEach(link => {
        const href = link.getAttribute('href');
        if (href && currentPage.includes(href)) {
            link.classList.add('active');
        }
    });
}

// ===== Post Interactions =====
function likePost(postId) {
    const btn = event.target.closest('.like-btn');
    if (!btn) return;

    btn.style.transform = 'scale(1.2)';
    
    fetch(`/posts/like/${postId}/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.total_likes !== undefined) {
            document.querySelector(`.like-count-${postId}`).textContent = data.total_likes;
            btn.classList.add('liked');
        }
    })
    .catch(error => console.error('Like error:', error))
    .finally(() => {
        setTimeout(() => btn.style.transform = 'scale(1)', 150);
    });
}

// ===== Utility Functions =====
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Debounce function for search inputs
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Format date to readable string
function formatDate(date) {
    const options = { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' };
    return new Date(date).toLocaleDateString('en-US', options);
}

// Character counter for textareas
function initializeCharacterCounter() {
    document.querySelectorAll('[data-char-count]').forEach(textarea => {
        const maxChars = parseInt(textarea.getAttribute('data-char-count'));
        const counter = textarea.nextElementSibling;
        
        textarea.addEventListener('input', function() {
            const remaining = maxChars - this.value.length;
            if (counter) {
                counter.textContent = `${this.value.length} / ${maxChars}`;
                counter.classList.toggle('text-danger', remaining < 50);
            }
        });
    });
}

// Initialize pagination
function initializePagination() {
    document.querySelectorAll('.pagination a').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const page = this.getAttribute('data-page');
            // Implement pagination logic
            window.location.href = `?page=${page}`;
        });
    });
}

// Lazy load images
function lazyLoadImages() {
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.classList.remove('lazy');
                    observer.unobserve(img);
                }
            });
        });

        document.querySelectorAll('img[data-src]').forEach(img => imageObserver.observe(img));
    }
}

// ===== Toast Notifications =====
function showToast(message, type = 'info') {
    const toastHtml = `
        <div class="toast align-items-center text-white bg-${type} border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    const toastContainer = document.querySelector('.toast-container') || createToastContainer();
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    
    const toastElement = toastContainer.lastElementChild;
    const toast = new bootstrap.Toast(toastElement);
    toast.show();
    
    toastElement.addEventListener('hidden.bs.toast', () => toastElement.remove());
}

function createToastContainer() {
    const container = document.createElement('div');
    container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
    document.body.appendChild(container);
    return container;
}

// ===== Search Functionality =====
const searchUsers = debounce(function(query) {
    if (!query) return;
    
    fetch(`/search/users/?q=${encodeURIComponent(query)}`)
        .then(response => response.json())
        .then(data => {
            // Update UI with search results
            displaySearchResults(data);
        });
}, 300);

function displaySearchResults(results) {
    const container = document.querySelector('.search-results');
    if (!container) return;
    
    if (results.length === 0) {
        container.innerHTML = '<p class="text-muted text-center">No results found</p>';
        return;
    }
    
    container.innerHTML = results.map(result => `
        <a href="${result.url}" class="search-result-item">
            ${result.title}
        </a>
    `).join('');
}

// ===== Dark Mode Toggle =====
function initializeDarkModeToggle() {
    const toggle = document.getElementById('dark-mode-toggle');
    if (!toggle) return;
    
    toggle.addEventListener('click', () => toggleTheme());
}

// ===== Initialize All on Load =====
document.addEventListener('DOMContentLoaded', () => {
    lazyLoadImages();
    initializeCharacterCounter();
    initializePagination();
    initializeDarkModeToggle();
});

// Export functions for global use
window.HobbyHub = {
    likePost,
    showToast,
    toggleTheme,
    searchUsers,
    getCookie,
    debounce,
    formatDate
};
