document.addEventListener('DOMContentLoaded', () => {
    // 1. Theme Management (Dark / Light Mode)
    const themeToggleBtn = document.getElementById('theme-toggle');
    const themeIcon = themeToggleBtn ? themeToggleBtn.querySelector('i') : null;
    
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);
    
    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            const currentTheme = document.documentElement.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            document.documentElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            updateThemeIcon(newTheme);
            
            // Trigger a custom event to notify charts to update colors if needed
            window.dispatchEvent(new CustomEvent('themechanged', { detail: { theme: newTheme } }));
        });
    }
    
    function updateThemeIcon(theme) {
        if (!themeIcon) return;
        if (theme === 'dark') {
            themeIcon.className = 'bi bi-sun-fill';
        } else {
            themeIcon.className = 'bi bi-moon-stars-fill';
        }
    }
    
    // 2. Mobile Sidebar Toggle
    const mobileToggleBtn = document.getElementById('mobile-toggle');
    const sidebar = document.querySelector('.sidebar');
    
    if (mobileToggleBtn && sidebar) {
        mobileToggleBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            sidebar.classList.toggle('show');
        });
        
        // Close sidebar when clicking outside on mobile
        document.addEventListener('click', (e) => {
            if (sidebar.classList.contains('show') && !sidebar.contains(e.target) && e.target !== mobileToggleBtn) {
                sidebar.classList.remove('show');
            }
        });
    }
    
    // 3. Simple Toast Notification System
    window.showToast = function(title, message, type = 'primary') {
        const toastContainer = document.getElementById('toast-container');
        if (!toastContainer) {
            // Create container if it doesn't exist
            const container = document.createElement('div');
            container.id = 'toast-container';
            container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
            container.style.zIndex = '110';
            document.body.appendChild(container);
        }
        
        const toastId = 'toast-' + Date.now();
        const iconMap = {
            'success': 'bi-check-circle-fill',
            'warning': 'bi-exclamation-triangle-fill',
            'danger': 'bi-slash-circle-fill',
            'primary': 'bi-info-circle-fill'
        };
        const icon = iconMap[type] || 'bi-info-circle-fill';
        const color = type === 'primary' ? 'var(--accent-color)' : `var(--${type})`;
        
        const toastHTML = `
            <div id="${toastId}" class="toast align-items-center border-0 shadow" role="alert" aria-live="assertive" aria-atomic="true">
                <div class="d-flex" style="background-color: var(--bg-secondary); color: var(--text-primary); border-radius: var(--border-radius); border-left: 4px solid ${color}">
                    <div class="toast-body d-flex align-items-center">
                        <i class="bi ${icon} me-2" style="color: ${color}; font-size: 1.2rem;"></i>
                        <div>
                            <strong>${title}</strong><br>
                            <span class="text-secondary" style="font-size: 0.85rem">${message}</span>
                        </div>
                    </div>
                    <button type="button" class="btn-close me-2 m-auto" data-bs-dismiss="toast" aria-label="Close" style="filter: var(--bs-close-white)"></button>
                </div>
            </div>
        `;
        
        document.getElementById('toast-container').insertAdjacentHTML('beforeend', toastHTML);
        const toastEl = document.getElementById(toastId);
        
        // Initialize bootstrap toast
        if (window.bootstrap && window.bootstrap.Toast) {
            const toast = new bootstrap.Toast(toastEl, { delay: 5000 });
            toast.show();
            
            toastEl.addEventListener('hidden.bs.toast', () => {
                toastEl.remove();
            });
        }
    };
    
    // 4. Initialize Bootstrap tooltips
    if (window.bootstrap && window.bootstrap.Tooltip) {
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }
    
    // 5. Global Speech Synthesis Female Voice helper
    window.setFemaleVoice = function(utterance) {
        if (!window.speechSynthesis) return;
        const voices = window.speechSynthesis.getVoices();
        const femaleVoiceKeywords = ['female', 'zira', 'samantha', 'aria', 'jenny', 'karen', 'hazel', 'susan', 'moira', 'victoria', 'tessa'];
        const enVoices = voices.filter(v => v.lang.startsWith('en'));
        
        let voice = null;
        for (let kw of femaleVoiceKeywords) {
            voice = enVoices.find(v => v.name.toLowerCase().includes(kw));
            if (voice) break;
        }
        if (!voice) {
            for (let kw of femaleVoiceKeywords) {
                voice = voices.find(v => v.name.toLowerCase().includes(kw));
                if (voice) break;
            }
        }
        if (!voice) {
            voice = enVoices[0] || voices[0];
        }
        if (voice) {
            utterance.voice = voice;
        }
    };
});
