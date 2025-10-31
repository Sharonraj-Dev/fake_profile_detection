// JavaScript for Fake Profile Detector

document.addEventListener('DOMContentLoaded', function() {
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Form validation and loading states
    const analysisForm = document.getElementById('analysis-form');
    if (analysisForm) {
        analysisForm.addEventListener('submit', function(e) {
            const submitButton = this.querySelector('button[type="submit"]');
            if (submitButton) {
                submitButton.disabled = true;
                submitButton.innerHTML = '<span class="loading"></span> Analyzing...';
            }
        });
    }

    // Dynamic platform selection
    const platformSelect = document.getElementById('id_platform');
    const profileUrlInput = document.getElementById('id_profile_url');

    if (platformSelect && profileUrlInput) {
        platformSelect.addEventListener('change', function() {
            const platform = this.value;
            let placeholder = 'https://example.com/profile';

            switch(platform) {
                case 'twitter':
                    placeholder = 'https://twitter.com/username';
                    break;
                case 'instagram':
                    placeholder = 'https://instagram.com/username';
                    break;
                case 'facebook':
                    placeholder = 'https://facebook.com/username';
                    break;
                default:
                    placeholder = 'https://example.com/profile';
            }

            profileUrlInput.placeholder = placeholder;
        });
    }
});

// API functions
async function analyzeProfileAPI(username) {
    try {
        const response = await fetch('/api/analyze/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCSRFToken()
            },
            body: JSON.stringify({ username: username })
        });

        if (!response.ok) {
            throw new Error('API request failed');
        }

        return await response.json();
    } catch (error) {
        console.error('Error analyzing profile:', error);
        return null;
    }
}

function getCSRFToken() {
    const name = 'csrftoken';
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