/**
 * ===========================================================================
 *  SentryAI — Frontend Application Logic
 * ===========================================================================
 *  Handles message analysis, result display, model stats loading,
 *  example buttons, and UI interactions.
 * ===========================================================================
 */

document.addEventListener('DOMContentLoaded', () => {

    // -----------------------------------------------------------------------
    //  DOM References
    // -----------------------------------------------------------------------
    const analyzeBtn = document.getElementById('analyzeBtn');
    const messageInput = document.getElementById('messageInput');
    const resultArea = document.getElementById('resultArea');
    const resultTitle = document.getElementById('resultTitle');
    const resultDesc = document.getElementById('resultDesc');
    const resultIcon = document.getElementById('resultIcon');
    const confidenceFill = document.getElementById('confidenceFill');
    const confidenceText = document.getElementById('confidenceText');
    const statusBadge = document.getElementById('statusBadge');
    const loader = document.getElementById('loader');
    const btnText = document.querySelector('.btn-text');
    const charCount = document.getElementById('charCount');
    const threatBadge = document.getElementById('threatBadge');
    const indicatorsList = document.getElementById('indicatorsList');
    const indicatorsSection = document.getElementById('indicatorsSection');

    // -----------------------------------------------------------------------
    //  Threat Type Configuration
    // -----------------------------------------------------------------------
    const threatConfig = {
        safe: {
            icon: '✅',
            iconBg: 'rgba(0, 242, 169, 0.12)',
            titleColor: '#00f2a9',
            badgeBg: 'rgba(0, 242, 169, 0.15)',
            badgeColor: '#00f2a9',
            badgeText: 'SAFE',
            fillColor: '#00f2a9',
            statusText: 'Secure',
            statusColor: '#00f2a9',
        },
        spam: {
            icon: '🚨',
            iconBg: 'rgba(255, 75, 110, 0.12)',
            titleColor: '#ff4b6e',
            badgeBg: 'rgba(255, 75, 110, 0.15)',
            badgeColor: '#ff4b6e',
            badgeText: 'SPAM',
            fillColor: '#ff4b6e',
            statusText: 'High Risk',
            statusColor: '#ff4b6e',
        },
        phishing: {
            icon: '🎣',
            iconBg: 'rgba(168, 85, 247, 0.12)',
            titleColor: '#a855f7',
            badgeBg: 'rgba(168, 85, 247, 0.15)',
            badgeColor: '#a855f7',
            badgeText: 'PHISHING',
            fillColor: '#a855f7',
            statusText: 'Critical',
            statusColor: '#a855f7',
        },
        fraud: {
            icon: '💰',
            iconBg: 'rgba(255, 107, 53, 0.12)',
            titleColor: '#ff6b35',
            badgeBg: 'rgba(255, 107, 53, 0.15)',
            badgeColor: '#ff6b35',
            badgeText: 'FRAUD',
            fillColor: '#ff6b35',
            statusText: 'Danger',
            statusColor: '#ff6b35',
        },
        promo: {
            icon: '📢',
            iconBg: 'rgba(249, 202, 36, 0.12)',
            titleColor: '#f9ca24',
            badgeBg: 'rgba(249, 202, 36, 0.15)',
            badgeColor: '#f9ca24',
            badgeText: 'PROMO',
            fillColor: '#f9ca24',
            statusText: 'Promotional',
            statusColor: '#f9ca24',
        },
    };

    // -----------------------------------------------------------------------
    //  Character Counter
    // -----------------------------------------------------------------------
    messageInput.addEventListener('input', () => {
        const len = messageInput.value.length;
        charCount.textContent = `${len} / 5000`;
    });

    // -----------------------------------------------------------------------
    //  Example Buttons
    // -----------------------------------------------------------------------
    document.querySelectorAll('.example-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            messageInput.value = btn.dataset.text;
            messageInput.dispatchEvent(new Event('input'));
            messageInput.focus();
        });
    });

    // -----------------------------------------------------------------------
    //  Client-Side Spam Detection (works without Flask server)
    // -----------------------------------------------------------------------
    function analyzeLocally(message) {
        const lower = message.toLowerCase();
        const indicators = [];
        let spamScore = 0;

        // --- Phishing patterns ---
        const phishingPatterns = [
            { regex: /verify\s+(your|ur)\s+(identity|account|details)/i, label: 'Asks to verify identity/account', weight: 3 },
            { regex: /account\s+(has\s+been|was)\s+(compromised|hacked|suspended|locked)/i, label: 'Claims account is compromised', weight: 3 },
            { regex: /confirm\s+(your|ur)\s+(password|credentials|login)/i, label: 'Asks to confirm credentials', weight: 3 },
            { regex: /unusual\s+(activity|sign.?in|login)/i, label: 'Claims unusual activity', weight: 2 },
            { regex: /security\s+alert/i, label: 'Fake security alert', weight: 2 },
            { regex: /update\s+(your|ur)\s+(payment|billing|card)/i, label: 'Asks to update payment info', weight: 2 },
            { regex: /click\s+(here|below|this\s+link)/i, label: 'Urges clicking a link', weight: 1 },
            { regex: /bit\.ly|tinyurl|short\.link|goo\.gl/i, label: 'Contains shortened URL', weight: 2 },
            { regex: /login\s+(immediately|now|asap)/i, label: 'Pressures immediate login', weight: 2 },
            { regex: /sbi|hdfc|icici|bank\s+of/i, label: 'References a bank name', weight: 1 },
        ];

        // --- Fraud patterns ---
        const fraudPatterns = [
            { regex: /you\s+(have\s+)?(won|inherited|been\s+selected)/i, label: 'Claims you won/inherited something', weight: 3 },
            { regex: /\$\s*[\d,]+,?\d{3,}/i, label: 'Mentions large sum of money', weight: 2 },
            { regex: /wire\s+transfer|western\s+union|money\s+gram/i, label: 'Mentions wire transfer', weight: 3 },
            { regex: /nigerian?\s+prince|foreign\s+(minister|diplomat)/i, label: 'Classic scam pattern', weight: 4 },
            { regex: /send\s+(us|me)\s+(your|ur)\s+(bank|account)/i, label: 'Requests bank details', weight: 3 },
            { regex: /claim\s+(your|the)\s+(prize|money|reward|fund)/i, label: 'Asks to claim a prize/fund', weight: 3 },
            { regex: /contact\s+(us|me)\s+(immediately|urgently|now)/i, label: 'Pressures urgent contact', weight: 2 },
            { regex: /next\s+of\s+kin|beneficiary/i, label: 'Uses inheritance scam language', weight: 3 },
        ];

        // --- Spam / promo patterns ---
        const spamPatterns = [
            { regex: /congratulations!?/i, label: 'Uses "Congratulations" hook', weight: 2 },
            { regex: /free\s+(gift|iphone|samsung|laptop|prize|trial)/i, label: 'Offers free items', weight: 3 },
            { regex: /limited\s+time\s+(offer|deal|only)/i, label: 'Creates false urgency', weight: 2 },
            { regex: /act\s+now|don'?t\s+miss|hurry/i, label: 'Pressures immediate action', weight: 2 },
            { regex: /buy\s+one\s+get|discount\s+\d+%|off\s+\d+%/i, label: 'Promotional discount language', weight: 2 },
            { regex: /subscribe|unsubscribe|opt.?out/i, label: 'Subscription/marketing language', weight: 1 },
            { regex: /100%\s+(free|guaranteed|safe)/i, label: 'Unrealistic guarantees', weight: 2 },
            { regex: /call\s+(now|today|toll.?free)/i, label: 'Urges calling immediately', weight: 2 },
            { regex: /winner|winning|selected\s+as/i, label: 'Claims you are a winner', weight: 3 },
            { regex: /\b(viagra|cialis|pharmacy|pills|weight\s*loss|enlargement)\b/i, label: 'Pharmaceutical spam keywords', weight: 4 },
        ];

        // --- General spam signals ---
        const generalSignals = [
            { test: () => (message.match(/!/g) || []).length >= 3, label: 'Excessive exclamation marks', weight: 1 },
            { test: () => message === message.toUpperCase() && message.length > 15, label: 'ALL CAPS text', weight: 2 },
            { test: () => /URGENT|IMPORTANT|ATTENTION|WARNING/i.test(message), label: 'Uses urgency keywords', weight: 1 },
            { test: () => (message.match(/https?:\/\/|www\./gi) || []).length >= 2, label: 'Contains multiple URLs', weight: 1 },
            { test: () => /\b\d{10,}\b/.test(message), label: 'Contains long phone numbers', weight: 1 },
        ];

        // Score phishing
        let phishingScore = 0;
        phishingPatterns.forEach(p => {
            if (p.regex.test(message)) {
                indicators.push('🎣 ' + p.label);
                phishingScore += p.weight;
                spamScore += p.weight;
            }
        });

        // Score fraud
        let fraudScore = 0;
        fraudPatterns.forEach(p => {
            if (p.regex.test(message)) {
                indicators.push('💰 ' + p.label);
                fraudScore += p.weight;
                spamScore += p.weight;
            }
        });

        // Score spam/promo
        let promoScore = 0;
        spamPatterns.forEach(p => {
            if (p.regex.test(message)) {
                indicators.push('🚨 ' + p.label);
                promoScore += p.weight;
                spamScore += p.weight;
            }
        });

        // General signals
        generalSignals.forEach(s => {
            if (s.test()) {
                indicators.push('⚠️ ' + s.label);
                spamScore += s.weight;
            }
        });

        // Determine threat type
        let threat_type = 'safe';
        let threat_label = 'Clean Message';
        let description = 'This message appears to be safe and legitimate. No spam, phishing, or fraud indicators were detected.';

        if (spamScore >= 3) {
            if (phishingScore >= fraudScore && phishingScore >= promoScore) {
                threat_type = 'phishing';
                threat_label = 'Phishing Attempt Detected';
                description = 'This message contains patterns commonly associated with phishing attacks. It attempts to trick you into revealing sensitive information.';
            } else if (fraudScore >= phishingScore && fraudScore >= promoScore) {
                threat_type = 'fraud';
                threat_label = 'Fraud Alert';
                description = 'This message exhibits characteristics of a financial fraud or scam. It uses deceptive tactics to extract money or personal information.';
            } else if (promoScore >= 4) {
                threat_type = 'spam';
                threat_label = 'Spam Detected';
                description = 'This message matches common spam patterns. It likely contains unsolicited promotional content or deceptive offers.';
            } else {
                threat_type = 'spam';
                threat_label = 'Spam Detected';
                description = 'This message contains multiple suspicious indicators commonly found in spam messages.';
            }
        }

        // Calculate confidence (0.0 to 1.0)
        const confidence = spamScore >= 3
            ? Math.min(0.55 + spamScore * 0.05, 0.98)
            : Math.max(0.70, 0.95 - spamScore * 0.1);

        return {
            prediction: spamScore >= 3 ? 1 : 0,
            label: spamScore >= 3 ? 'spam' : 'ham',
            confidence: parseFloat(confidence.toFixed(4)),
            threat_type,
            threat_label,
            description,
            indicators,
        };
    }

    // -----------------------------------------------------------------------
    //  Analyze Button — Main Prediction Flow
    //  Tries server first, falls back to client-side detection
    // -----------------------------------------------------------------------
    analyzeBtn.addEventListener('click', async () => {
        const message = messageInput.value.trim();

        if (!message) {
            shakeElement(messageInput);
            return;
        }

        // UI State: Loading
        setLoadingState(true);
        resultArea.classList.add('hidden');

        try {
            const response = await fetch('/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message }),
            });

            if (!response.ok) throw new Error('Server error');
            const data = await response.json();

            setTimeout(() => {
                showResult(data);
            }, 600);

        } catch (error) {
            // Server unavailable — use client-side analysis
            console.log('Server offline, using client-side analysis.');
            const data = analyzeLocally(message);

            setTimeout(() => {
                showResult(data);
            }, 800);
        }
    });

    // -----------------------------------------------------------------------
    //  Display Result
    // -----------------------------------------------------------------------
    function showResult(data) {
        const type = data.threat_type || (data.prediction === 1 ? 'spam' : 'safe');
        const config = threatConfig[type] || threatConfig.spam;
        const confidence = Math.round((data.confidence || 0.95) * 100);

        // Result header
        resultIcon.textContent = config.icon;
        resultIcon.style.background = config.iconBg;

        resultTitle.textContent = data.threat_label || (data.prediction === 1 ? 'Spam Detected' : 'Clean Message');
        resultTitle.style.color = config.titleColor;

        threatBadge.textContent = config.badgeText;
        threatBadge.style.background = config.badgeBg;
        threatBadge.style.color = config.badgeColor;

        // Description
        resultDesc.textContent = data.description || 'Analysis complete.';

        // Confidence gauge
        confidenceText.textContent = confidence + '%';
        confidenceFill.style.width = '0%';
        confidenceFill.style.background = config.fillColor;

        // Status badge
        statusBadge.textContent = config.statusText;
        statusBadge.style.color = config.statusColor;

        // Indicators
        if (data.indicators && data.indicators.length > 0) {
            indicatorsSection.style.display = 'block';
            indicatorsList.innerHTML = '';
            data.indicators.forEach(indicator => {
                const li = document.createElement('li');
                li.textContent = indicator;
                li.style.borderLeftColor = config.fillColor;
                indicatorsList.appendChild(li);
            });
        } else {
            indicatorsSection.style.display = 'none';
        }

        // Show result area
        resultArea.classList.remove('hidden');

        // Animate confidence bar (delay for visual effect)
        requestAnimationFrame(() => {
            setTimeout(() => {
                confidenceFill.style.width = confidence + '%';
            }, 100);
        });

        setLoadingState(false);
    }

    // -----------------------------------------------------------------------
    //  Loading State
    // -----------------------------------------------------------------------
    function setLoadingState(loading) {
        analyzeBtn.disabled = loading;
        if (loading) {
            btnText.style.opacity = '0';
            loader.style.display = 'block';
            statusBadge.textContent = 'Analyzing...';
            statusBadge.style.color = '#4facfe';
        } else {
            btnText.style.opacity = '1';
            loader.style.display = 'none';
        }
    }

    // -----------------------------------------------------------------------
    //  Shake animation for empty input
    // -----------------------------------------------------------------------
    function shakeElement(el) {
        el.style.animation = 'none';
        el.offsetHeight; // trigger reflow
        el.style.animation = 'shake 0.4s ease';
        setTimeout(() => { el.style.animation = ''; }, 400);
    }

    // -----------------------------------------------------------------------
    //  Error display
    // -----------------------------------------------------------------------
    function showError(msg) {
        resultArea.classList.remove('hidden');
        resultIcon.textContent = '⚠️';
        resultIcon.style.background = 'rgba(255, 75, 110, 0.12)';
        resultTitle.textContent = 'Connection Error';
        resultTitle.style.color = '#ff4b6e';
        threatBadge.textContent = 'OFFLINE';
        threatBadge.style.background = 'rgba(255, 75, 110, 0.15)';
        threatBadge.style.color = '#ff4b6e';
        resultDesc.textContent = msg;
        indicatorsSection.style.display = 'none';
        confidenceFill.style.width = '0%';
        confidenceText.textContent = '—';
    }

    // -----------------------------------------------------------------------
    //  Load Model Stats
    // -----------------------------------------------------------------------
    async function loadStats() {
        try {
            const response = await fetch('/api/stats');
            if (!response.ok) return;
            const data = await response.json();

            const statsGrid = document.getElementById('statsGrid');
            if (!statsGrid) return;

            const bestModel = data.best_model;
            statsGrid.innerHTML = '';

            const modelOrder = ['Naive Bayes', 'Logistic Regression', 'Random Forest', 'SVM'];

            modelOrder.forEach(name => {
                if (!data[name]) return;
                const m = data[name];
                const isBest = name === bestModel;

                const card = document.createElement('div');
                card.className = 'stat-card' + (isBest ? ' best-model' : '');

                card.innerHTML = `
                    <div class="stat-card-header">
                        <span class="stat-card-name">${name}</span>
                        ${isBest ? '<span class="best-badge">★ Best</span>' : ''}
                    </div>
                    <div class="stat-metrics">
                        <div class="stat-metric">
                            <span class="stat-metric-label">Accuracy</span>
                            <span class="stat-metric-value">${(m.accuracy * 100).toFixed(1)}%</span>
                        </div>
                        <div class="stat-metric">
                            <span class="stat-metric-label">Precision</span>
                            <span class="stat-metric-value">${(m.precision * 100).toFixed(1)}%</span>
                        </div>
                        <div class="stat-metric">
                            <span class="stat-metric-label">Recall</span>
                            <span class="stat-metric-value">${(m.recall * 100).toFixed(1)}%</span>
                        </div>
                        <div class="stat-metric">
                            <span class="stat-metric-label">F1 Score</span>
                            <span class="stat-metric-value">${(m.f1_score * 100).toFixed(1)}%</span>
                        </div>
                    </div>
                `;

                statsGrid.appendChild(card);
            });

        } catch (err) {
            console.log('Stats not loaded (server may not be ready):', err.message);
        }
    }

    // Load stats on page load
    loadStats();

    // -----------------------------------------------------------------------
    //  Keyboard shortcut: Ctrl+Enter to analyze
    // -----------------------------------------------------------------------
    messageInput.addEventListener('keydown', (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            analyzeBtn.click();
        }
    });
});

/* Shake animation (added via JS) */
const shakeStyle = document.createElement('style');
shakeStyle.textContent = `
    @keyframes shake {
        0%, 100% { transform: translateX(0); }
        20% { transform: translateX(-8px); }
        40% { transform: translateX(8px); }
        60% { transform: translateX(-5px); }
        80% { transform: translateX(5px); }
    }
`;
document.head.appendChild(shakeStyle);
