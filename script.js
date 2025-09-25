// Page Navigation Functions
function showHomepage() {
    document.getElementById('welcome-page').classList.add('hidden');
    document.getElementById('homepage').classList.remove('hidden');
    document.getElementById('dashboard').classList.add('hidden');
    document.getElementById('admin-panel').classList.add('hidden');
}

function showDashboard() {
    document.getElementById('welcome-page').classList.add('hidden');
    document.getElementById('homepage').classList.add('hidden');
    document.getElementById('dashboard').classList.remove('hidden');
    document.getElementById('admin-panel').classList.add('hidden');
}

function showAdminPanel() {
    document.getElementById('welcome-page').classList.add('hidden');
    document.getElementById('homepage').classList.add('hidden');
    document.getElementById('dashboard').classList.add('hidden');
    document.getElementById('admin-panel').classList.remove('hidden');
}

// Modal Functions
function showVolunteerForm() {
    document.getElementById('volunteer-modal').classList.remove('hidden');
}

function showNGOForm() {
    document.getElementById('ngo-modal').classList.remove('hidden');
}

function showJoinForm() {
    showVolunteerForm();
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.add('hidden');
}

// Smooth Scrolling for Navigation Links
document.addEventListener('DOMContentLoaded', function() {
    // Add smooth scrolling to all navigation links
    const navLinks = document.querySelectorAll('a[href^="#"]');
    
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            const targetId = this.getAttribute('href');
            const targetSection = document.querySelector(targetId);
            
            if (targetSection) {
                targetSection.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Contact Form Submission
    const contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const formData = new FormData(this);
            const name = formData.get('name');
            const email = formData.get('email');
            const message = formData.get('message');
            
            // Simulate form submission
            alert(`Thank you, ${name}! Your message has been sent. We'll get back to you at ${email} soon.`);
            
            // Reset form
            this.reset();
        });
    }

    // Volunteer Registration Form
    const volunteerModal = document.getElementById('volunteer-modal');
    if (volunteerModal) {
        const form = volunteerModal.querySelector('form');
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const formData = new FormData(this);
            const name = formData.get('vol-name') || document.getElementById('vol-name').value;
            
            alert(`Welcome to SevaSetu, ${name}! Your volunteer registration has been submitted. You'll receive a confirmation email shortly.`);
            
            closeModal('volunteer-modal');
            this.reset();
        });
    }

    // NGO Registration Form
    const ngoModal = document.getElementById('ngo-modal');
    if (ngoModal) {
        const form = ngoModal.querySelector('form');
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const formData = new FormData(this);
            const orgName = formData.get('ngo-name') || document.getElementById('ngo-name').value;
            
            alert(`Thank you for registering ${orgName} with SevaSetu! Your application is under review and you'll hear from us within 2-3 business days.`);
            
            closeModal('ngo-modal');
            this.reset();
        });
    }

    // Close modals when clicking outside
    window.addEventListener('click', function(e) {
        const modals = document.querySelectorAll('.modal');
        modals.forEach(modal => {
            if (e.target === modal) {
                modal.classList.add('hidden');
            }
        });
    });

    // Add animation to stats cards on scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);

    // Observe all cards for animation
    const cards = document.querySelectorAll('.stat-card, .awareness-card, .step');
    cards.forEach(card => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(30px)';
        card.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(card);
    });

    // Add counter animation to stats
    function animateCounter(element, target) {
        let current = 0;
        const increment = target / 100;
        const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            element.textContent = Math.floor(current).toLocaleString() + '+';
        }, 20);
    }

    // Animate stats when they come into view
    const statsObserver = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const h3 = entry.target.querySelector('h3');
                const text = h3.textContent;
                const number = parseInt(text.replace(/[^\d]/g, ''));
                
                if (number && !entry.target.classList.contains('animated')) {
                    entry.target.classList.add('animated');
                    animateCounter(h3, number);
                }
            }
        });
    }, { threshold: 0.5 });

    const statCards = document.querySelectorAll('.stat-card');
    statCards.forEach(card => {
        statsObserver.observe(card);
    });
});

// Dashboard Functions
function updateTaskStatus(taskElement, status) {
    const statusElement = taskElement.querySelector('.status');
    statusElement.textContent = status;
    statusElement.className = `status ${status.toLowerCase()}`;
}

// Admin Panel Functions
function approveProject(button) {
    const item = button.closest('.approval-item');
    const projectName = item.querySelector('h4').textContent;
    
    if (confirm(`Are you sure you want to approve "${projectName}"?`)) {
        item.style.background = '#d4edda';
        item.innerHTML = `
            <div>
                <h4>${projectName}</h4>
                <p>Status: Approved ✓</p>
            </div>
        `;
        
        setTimeout(() => {
            item.style.opacity = '0';
            setTimeout(() => item.remove(), 300);
        }, 1500);
    }
}

function rejectProject(button) {
    const item = button.closest('.approval-item');
    const projectName = item.querySelector('h4').textContent;
    
    if (confirm(`Are you sure you want to reject "${projectName}"?`)) {
        item.style.background = '#f8d7da';
        item.innerHTML = `
            <div>
                <h4>${projectName}</h4>
                <p>Status: Rejected ✗</p>
            </div>
        `;
        
        setTimeout(() => {
            item.style.opacity = '0';
            setTimeout(() => item.remove(), 300);
        }, 1500);
    }
}

// Add event listeners for admin buttons
document.addEventListener('DOMContentLoaded', function() {
    // Add click handlers for approve/reject buttons
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('btn-success')) {
            approveProject(e.target);
        } else if (e.target.classList.contains('btn-danger')) {
            rejectProject(e.target);
        }
    });
});

// Utility Functions
function showNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? '#4caf50' : '#f44336'};
        color: white;
        padding: 15px 25px;
        border-radius: 5px;
        z-index: 3000;
        opacity: 0;
        transform: translateX(100%);
        transition: all 0.3s ease;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.opacity = '1';
        notification.style.transform = 'translateX(0)';
    }, 100);
    
    setTimeout(() => {
        notification.style.opacity = '0';
        notification.style.transform = 'translateX(100%)';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Add loading states for buttons
function addLoadingState(button, originalText) {
    button.disabled = true;
    button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
    
    setTimeout(() => {
        button.disabled = false;
        button.innerHTML = originalText;
    }, 2000);
}

// Enhanced form validation
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

function validatePhone(phone) {
    const re = /^[\+]?[1-9][\d]{0,15}$/;
    return re.test(phone.replace(/\s/g, ''));
}

// Add real-time form validation
document.addEventListener('DOMContentLoaded', function() {
    const emailInputs = document.querySelectorAll('input[type="email"]');
    const phoneInputs = document.querySelectorAll('input[type="tel"]');
    
    emailInputs.forEach(input => {
        input.addEventListener('blur', function() {
            if (this.value && !validateEmail(this.value)) {
                this.style.borderColor = '#f44336';
                showNotification('Please enter a valid email address', 'error');
            } else {
                this.style.borderColor = '#4caf50';
            }
        });
    });
    
    phoneInputs.forEach(input => {
        input.addEventListener('blur', function() {
            if (this.value && !validatePhone(this.value)) {
                this.style.borderColor = '#f44336';
                showNotification('Please enter a valid phone number', 'error');
            } else {
                this.style.borderColor = '#4caf50';
            }
        });
    });
});

// Add search functionality for dashboard
function searchTasks(searchTerm) {
    const tasks = document.querySelectorAll('.task-item');
    
    tasks.forEach(task => {
        const title = task.querySelector('h4').textContent.toLowerCase();
        const description = task.querySelector('p').textContent.toLowerCase();
        
        if (title.includes(searchTerm.toLowerCase()) || description.includes(searchTerm.toLowerCase())) {
            task.style.display = 'block';
        } else {
            task.style.display = 'none';
        }
    });
}

// Add keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Ctrl/Cmd + H for homepage
    if ((e.ctrlKey || e.metaKey) && e.key === 'h') {
        e.preventDefault();
        showHomepage();
    }
    
    // Ctrl/Cmd + D for dashboard
    if ((e.ctrlKey || e.metaKey) && e.key === 'd') {
        e.preventDefault();
        showDashboard();
    }
    
    // Escape to close modals
    if (e.key === 'Escape') {
        const visibleModals = document.querySelectorAll('.modal:not(.hidden)');
        visibleModals.forEach(modal => modal.classList.add('hidden'));
    }
});

// Add progress tracking
function updateProgress() {
    const progressBars = document.querySelectorAll('.progress-bar');
    
    progressBars.forEach(bar => {
        const target = parseInt(bar.dataset.target);
        let current = 0;
        
        const interval = setInterval(() => {
            current += 2;
            bar.style.width = current + '%';
            
            if (current >= target) {
                clearInterval(interval);
            }
        }, 50);
    });
}

// Initialize tooltips
function initTooltips() {
    const tooltipElements = document.querySelectorAll('[data-tooltip]');
    
    tooltipElements.forEach(element => {
        element.addEventListener('mouseenter', function() {
            const tooltip = document.createElement('div');
            tooltip.className = 'tooltip';
            tooltip.textContent = this.dataset.tooltip;
            tooltip.style.cssText = `
                position: absolute;
                background: #333;
                color: white;
                padding: 8px 12px;
                border-radius: 4px;
                font-size: 0.8rem;
                z-index: 1000;
                pointer-events: none;
                opacity: 0;
                transition: opacity 0.3s ease;
            `;
            
            document.body.appendChild(tooltip);
            
            const rect = this.getBoundingClientRect();
            tooltip.style.left = rect.left + (rect.width / 2) - (tooltip.offsetWidth / 2) + 'px';
            tooltip.style.top = rect.top - tooltip.offsetHeight - 10 + 'px';
            
            setTimeout(() => tooltip.style.opacity = '1', 100);
            
            this.addEventListener('mouseleave', function() {
                tooltip.remove();
            }, { once: true });
        });
    });
}

// Initialize all features when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initTooltips();
    
    // Add fade-in animation to page sections
    const sections = document.querySelectorAll('section');
    sections.forEach((section, index) => {
        section.style.opacity = '0';
        section.style.transform = 'translateY(20px)';
        section.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        section.style.transitionDelay = (index * 0.1) + 's';
        
        setTimeout(() => {
            section.style.opacity = '1';
            section.style.transform = 'translateY(0)';
        }, 100);
    });
});