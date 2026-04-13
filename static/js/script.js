/* Question Answering System - Main JavaScript */

document.addEventListener('DOMContentLoaded', function() {
    const qaForm = document.getElementById('qaForm');
    const askBtn = document.getElementById('askBtn');
    const contextInput = document.getElementById('context');
    const questionInput = document.getElementById('question');
    const resultsSection = document.getElementById('resultsSection');
    const loadingSpinner = document.getElementById('loadingSpinner');
    const answerCard = document.getElementById('answerCard');
    const errorAlert = document.getElementById('errorAlert');
    const copyBtn = document.getElementById('copyBtn');
    const shareBtn = document.getElementById('shareBtn');

    // Form submission
    qaForm.addEventListener('submit', async function(e) {
        e.preventDefault();

        const context = contextInput.value.trim();
        const question = questionInput.value.trim();

        // Validate inputs
        if (!context) {
            showError('Please enter a context/paragraph');
            return;
        }

        if (!question) {
            showError('Please enter a question');
            return;
        }

        if (context.length < 10) {
            showError('Context is too short (minimum 10 characters)');
            return;
        }

        if (question.length < 3) {
            showError('Question is too short (minimum 3 characters)');
            return;
        }

        // Show loading state
        askBtn.disabled = true;
        askBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
        resultsSection.style.display = 'block';
        loadingSpinner.style.display = 'block';
        answerCard.style.display = 'none';
        errorAlert.style.display = 'none';

        try {
            const response = await fetch('/api/ask', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    context: context,
                    question: question
                })
            });

            const data = await response.json();

            loadingSpinner.style.display = 'none';

            if (data.success) {
                displayAnswer(data);
                answerCard.style.display = 'block';
            } else {
                showError(data.error || 'An error occurred. Please try again.');
            }
        } catch (error) {
            loadingSpinner.style.display = 'none';
            showError('Network error: ' + error.message);
            console.error('Error:', error);
        } finally {
            askBtn.disabled = false;
            askBtn.innerHTML = '<i class="fas fa-paper-plane me-2"></i>Get Answer';
        }
    });

    // Display answer
    function displayAnswer(data) {
        const answerText = document.getElementById('answerText');
        const confidenceScore = document.getElementById('confidenceScore');
        const confidenceBar = document.getElementById('confidenceBar');
        const contextSnippet = document.getElementById('contextSnippet');
        const alternativesSection = document.getElementById('alternativesSection');
        const alternativesList = document.getElementById('alternativesList');

        // Main answer
        answerText.textContent = data.answer || 'No answer found';

        // Confidence
        const confidence = Math.round((data.confidence || 0) * 100);
        confidenceScore.textContent = confidence + '%';
        confidenceBar.style.width = confidence + '%';

        // Color code confidence
        confidenceBar.className = 'progress-bar';
        if (confidence >= 70) {
            confidenceBar.classList.add('bg-success');
        } else if (confidence >= 50) {
            confidenceBar.classList.add('bg-warning');
        } else {
            confidenceBar.classList.add('bg-danger');
        }

        // Context snippet
        contextSnippet.textContent = data.context_snippet || '';

        // Alternatives
        if (data.alternatives && data.alternatives.length > 0) {
            alternativesList.innerHTML = '';
            data.alternatives.forEach((alt, index) => {
                const altElement = document.createElement('div');
                altElement.className = 'alternative-item';
                altElement.innerHTML = `
                    <div class="d-flex justify-content-between align-items-start">
                        <div class="flex-grow-1">
                            <strong>${index + 2}.</strong> ${alt.answer}
                        </div>
                        <small class="badge bg-secondary ms-2">${Math.round(alt.confidence * 100)}%</small>
                    </div>
                `;
                altElement.addEventListener('click', () => {
                    answerText.textContent = alt.answer;
                    confidenceScore.textContent = Math.round(alt.confidence * 100) + '%';
                    confidenceBar.style.width = (alt.confidence * 100) + '%';
                });
                alternativesList.appendChild(altElement);
            });
            alternativesSection.style.display = 'block';
        } else {
            alternativesSection.style.display = 'none';
        }
    }

    // Show error
    function showError(message) {
        const errorMessage = document.getElementById('errorMessage');
        errorMessage.textContent = message;
        errorAlert.style.display = 'block';
    }

    // Copy answer
    copyBtn.addEventListener('click', function() {
        const answerText = document.getElementById('answerText').textContent;
        navigator.clipboard.writeText(answerText).then(() => {
            const originalText = copyBtn.innerHTML;
            copyBtn.innerHTML = '<i class="fas fa-check me-2"></i>Copied!';
            setTimeout(() => {
                copyBtn.innerHTML = originalText;
            }, 2000);
        });
    });

    // Share answer
    shareBtn.addEventListener('click', function() {
        const answerText = document.getElementById('answerText').textContent;
        const question = questionInput.value;
        const shareText = `Question: ${question}\n\nAnswer: ${answerText}\n\nGenerated by BERT QA System`;

        if (navigator.share) {
            navigator.share({
                title: 'QA Answer',
                text: shareText
            });
        } else {
            // Fallback: copy to clipboard
            navigator.clipboard.writeText(shareText).then(() => {
                const originalText = shareBtn.innerHTML;
                shareBtn.innerHTML = '<i class="fas fa-check me-2"></i>Copied!';
                setTimeout(() => {
                    shareBtn.innerHTML = originalText;
                }, 2000);
            });
        }
    });

    // Smooth scrolling
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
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

    async function sendMessage() {

        const input =
            document.getElementById("chat-input");

        const message =
            input.value.trim();

        if (!message) return;

        const chatBox =
            document.getElementById("chat-box");

        chatBox.innerHTML +=
            `<div class="user-message">
                ${message}
            </div>`;

        input.value = "";

        try {

            const response =
                await fetch("/api/chat", {

                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({
                        message: message
                    })

                });

            const data =
                await response.json();

            const formattedReply =
                marked.parse(data.reply);

            chatBox.innerHTML +=
                `<div class="bot-message">
                    ${formattedReply}
                </div>`;

            chatBox.scrollTop =
                chatBox.scrollHeight;

        }

        catch (error) {

            console.error(error);

            chatBox.innerHTML +=
                `<div class="bot-message">
                    Error connecting to AI.
                </div>`;
        }

    }

    const sendBtn =
        document.getElementById("sendBtn");

    if (sendBtn) {

        sendBtn.addEventListener(
            "click",
            sendMessage
        );

    }
    // Example context for demo
    const exampleContext = `
        Artificial Intelligence (AI) is intelligence demonstrated by machines, in contrast to the natural intelligence 
        displayed by humans and some animals. Leading AI textbooks define the field as the study of "intelligent agents": 
        any system that perceives its environment and takes actions that maximize its chance of achieving its goals. AI 
        applications include advanced web search engines, recommendation systems, understanding human speech, autonomous vehicles, 
        decision-making in strategic games, and competing in professional esports. As machines become increasingly capable, 
        tasks considered to require "intelligence" are often removed from the definition of AI, a phenomenon known as 
        the AI effect. For instance, optical character recognition is frequently excluded from things considered to be AI, 
        having become a routine technology. Artificial intelligence was founded as an academic discipline in 1956.
    `;

    // Load example (optional - comment out if not needed)
    // contextInput.placeholder = 'Paste the paragraph here... Click "Load Example" to try';
    // window.loadExample = function() {
    //     contextInput.value = exampleContext.trim();
    // };
});
