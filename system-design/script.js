// Smooth scroll for navigation links
document.addEventListener('DOMContentLoaded', function() {
    // Navigation smooth scroll
    const navLinks = document.querySelectorAll('.sticky-nav a');
    
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            const targetSection = document.querySelector(targetId);
            
            if (targetSection) {
                const offsetTop = targetSection.offsetTop - 80;
                window.scrollTo({
                    top: offsetTop,
                    behavior: 'smooth'
                });
            }
        });
    });

    // Highlight active navigation item on scroll
    const sections = document.querySelectorAll('.section');
    const navItems = document.querySelectorAll('.sticky-nav a');

    function highlightNav() {
        let current = '';
        
        sections.forEach(section => {
            const sectionTop = section.offsetTop - 100;
            const sectionHeight = section.clientHeight;
            
            if (window.pageYOffset >= sectionTop && window.pageYOffset < sectionTop + sectionHeight) {
                current = section.getAttribute('id');
            }
        });

        navItems.forEach(item => {
            item.classList.remove('active');
            if (item.getAttribute('href') === `#${current}`) {
                item.classList.add('active');
            }
        });
    }

    window.addEventListener('scroll', highlightNav);
    highlightNav();

    // Animate elements on scroll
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

    // Observe cards and components
    const animatedElements = document.querySelectorAll('.card, .role-card, .workflow-card, .component-card, .tech-category');
    animatedElements.forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(el);
    });

    // Role card hover effects
    const roleCards = document.querySelectorAll('.role-card');
    roleCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.borderTopColor = getRoleColor(this.dataset.role);
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.borderTopColor = '';
        });
    });

    // Add click animation to feature cards
    const featureCards = document.querySelectorAll('.feature-card');
    featureCards.forEach(card => {
        card.addEventListener('click', function() {
            this.style.transform = 'scale(0.95)';
            setTimeout(() => {
                this.style.transform = '';
            }, 150);
        });
    });

    // Animate workflow steps on scroll
    const workflowSteps = document.querySelectorAll('.step');
    const stepObserver = new IntersectionObserver(function(entries) {
        entries.forEach((entry, index) => {
            if (entry.isIntersecting) {
                setTimeout(() => {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'scale(1)';
                }, index * 200);
            }
        });
    }, observerOptions);

    workflowSteps.forEach(step => {
        step.style.opacity = '0';
        step.style.transform = 'scale(0.8)';
        step.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
        stepObserver.observe(step);
    });

    // Add interactive tooltip for tech badges
    const techBadges = document.querySelectorAll('.tech-badge');
    techBadges.forEach(badge => {
        badge.addEventListener('mouseenter', function() {
            this.style.transform = 'scale(1.1)';
            this.style.cursor = 'pointer';
        });
        
        badge.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
        });
    });

    // Parallax effect for header
    let lastScroll = 0;
    window.addEventListener('scroll', function() {
        const currentScroll = window.pageYOffset;
        const header = document.querySelector('header');
        
        if (currentScroll <= 0) {
            header.style.transform = 'translateY(0)';
        }
        
        lastScroll = currentScroll;
    });
});

// Get role color for border
function getRoleColor(role) {
    const colors = {
        'member': '#1976d2',
        'shift_leader': '#f57c00',
        'village_leader': '#388e3c',
        'higher_leader': '#7b1fa2'
    };
    return colors[role] || '#4caf50';
}

// Add active state styling
const style = document.createElement('style');
style.textContent = `
    .sticky-nav a.active {
        background-color: var(--accent-color);
        color: white;
    }
`;
document.head.appendChild(style);

// Console welcome message
console.log('%cIRONDO RWANDA System Design', 'color: #1a472a; font-size: 20px; font-weight: bold;');
console.log('%cCommunity Patrol Management System', 'color: #2d8659; font-size: 14px;');

