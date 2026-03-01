// Global variables
let currentView = 'ask';
let sidebarCollapsed = false;
let conversationHistory = [];
let todayItems = [];
let currentDraggedFile = null;
let uploadedFiles = [];

// Voice recording variables
let recognition = null;
let isRecording = false;
let finalTranscript = '';

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    console.log("🚀 KLU Chatbot Frontend Initialized");
    
    // Load history from localStorage if available
    loadHistoryFromStorage();
    
    // Add welcome message
    showWelcomeMessage();
    
    // Add event listener for Enter key
    const input = document.getElementById('user-input');
    if (input) {
        input.addEventListener('keypress', handleEnter);
    }
    
    // Check backend connection
    checkBackendConnection();
    
    // Initialize speech recognition
    initializeSpeechRecognition();
});

// Initialize speech recognition
function initializeSpeechRecognition() {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        recognition = new SpeechRecognition();
        
        setupRecognitionEvents();
        return true;
    } else {
        showNotification('Speech recognition is not supported in your browser. Please try Chrome or Edge.', 'error');
        return false;
    }
}

// Setup recognition event handlers
function setupRecognitionEvents() {
    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.lang = 'en-US';
    
    recognition.onstart = function() {
        console.log('🎤 Voice recognition started');
        updateRecordingUI(true);
    };
    
    recognition.onresult = function(event) {
        let interimTranscript = '';
        
        for (let i = event.resultIndex; i < event.results.length; i++) {
            const transcript = event.results[i][0].transcript;
            if (event.results[i].isFinal) {
                finalTranscript += transcript + ' ';
            } else {
                interimTranscript += transcript;
            }
        }
        
        updateVoiceTranscript(finalTranscript, interimTranscript);
    };
    
    recognition.onerror = function(event) {
        console.error('❌ Speech recognition error:', event.error);
        let errorMessage = 'Voice recognition error';
        
        switch(event.error) {
            case 'no-speech':
                errorMessage = 'No speech detected. Please try again.';
                break;
            case 'audio-capture':
                errorMessage = 'Microphone not available. Please check your permissions.';
                break;
            case 'not-allowed':
                errorMessage = 'Microphone permission denied. Please allow microphone access.';
                break;
            case 'network':
                errorMessage = 'Network error. Please check your internet connection.';
                break;
            default:
                errorMessage = `Error: ${event.error}`;
        }
        
        showNotification(errorMessage, 'error');
        isRecording = false;
        updateRecordingUI(false);
        
        // Recreate recognition object for next use
        setTimeout(() => {
            initializeSpeechRecognition();
        }, 1000);
    };
    
    recognition.onend = function() {
        console.log('🔇 Voice recognition ended');
        isRecording = false;
        updateRecordingUI(false);
        
        // If we have a final transcript, send it as a message
        if (finalTranscript.trim()) {
            sendVoiceMessage(finalTranscript.trim());
            finalTranscript = '';
        } else {
            // Clear transcript if no speech was detected
            clearTranscriptDisplay();
        }
        
        // Recreate recognition object for next use
        setTimeout(() => {
            initializeSpeechRecognition();
        }, 500);
    };
}

// Start voice recording
function startVoiceRecording() {
    if (isRecording) {
        stopRecording();
        return;
    }
    
    // Always reinitialize recognition to ensure it works multiple times
    if (!initializeSpeechRecognition()) {
        return;
    }
    
    try {
        // Clear everything for fresh recording
        finalTranscript = '';
        clearTranscriptDisplay();
        
        // Small delay to ensure UI is updated
        setTimeout(() => {
            recognition.start();
            isRecording = true;
            console.log('🎤 Started voice recording');
        }, 100);
    } catch (error) {
        console.error('❌ Failed to start recognition:', error);
        showNotification('Failed to start voice recording. Please try again.', 'error');
        
        // Try to reinitialize for next attempt
        setTimeout(() => {
            initializeSpeechRecognition();
        }, 1000);
    }
}

// Stop voice recording
function stopRecording() {
    if (recognition && isRecording) {
        try {
            recognition.stop();
        } catch (error) {
            console.log('Recognition already stopped');
        }
        isRecording = false;
        console.log('🔇 Stopped voice recording');
    }
}

// Update recording UI
function updateRecordingUI(recording) {
    const recordButton = document.getElementById('voice-record-btn');
    const voiceStatus = document.getElementById('voice-status');
    const voiceIcon = document.querySelector('.voice-icon i');
    
    if (recordButton) {
        if (recording) {
            recordButton.innerHTML = '<i class="bi bi-stop-fill me-2"></i>Stop Recording';
            recordButton.classList.remove('btn-primary');
            recordButton.classList.add('btn-danger');
        } else {
            recordButton.innerHTML = '<i class="bi bi-mic-fill me-2"></i>Start Recording';
            recordButton.classList.remove('btn-danger');
            recordButton.classList.add('btn-primary');
        }
    }
    
    if (voiceStatus) {
        voiceStatus.textContent = recording ? 'Listening... Speak now!' : 'Click to start recording';
        voiceStatus.className = recording ? 'text-success fw-bold' : 'text-muted';
    }
    
    if (voiceIcon) {
        if (recording) {
            voiceIcon.style.color = '#dc3545';
            voiceIcon.classList.add('recording-pulse');
        } else {
            voiceIcon.style.color = '#7e95da';
            voiceIcon.classList.remove('recording-pulse');
        }
    }
}

// Update voice transcript display
function updateVoiceTranscript(finalText, interimText) {
    const transcriptDiv = document.getElementById('voice-transcript');
    if (transcriptDiv) {
        const fullText = finalText + interimText;
        if (fullText.trim()) {
            transcriptDiv.innerHTML = fullText;
        } else {
            transcriptDiv.innerHTML = '<span class="text-muted">Start speaking...</span>';
        }
    }
}

// Clear transcript display
function clearTranscriptDisplay() {
    const transcriptDiv = document.getElementById('voice-transcript');
    if (transcriptDiv) {
        transcriptDiv.innerHTML = '<span class="text-muted">Start speaking...</span>';
    }
}

// Send voice message as text
function sendVoiceMessage(message) {
    // Switch to ask view and send the message
    switchView('ask');
    
    setTimeout(() => {
        const input = document.getElementById('user-input');
        if (input) {
            input.value = message;
            sendMessage();
        }
    }, 500);
}

// Show welcome message
function showWelcomeMessage() {
    const chatBox = document.getElementById('chat-box');
    if (!chatBox) return;
    
    // Clear chat box
    chatBox.innerHTML = '';
    
    const welcomeMessage = document.createElement('div');
    welcomeMessage.className = 'welcome-message';
    welcomeMessage.innerHTML = `
        <h3>Welcome to KLU AI Chatbot</h3>
        <p>Ask me anything about KLU University, courses, admissions, or general knowledge.</p>
        <p>Try asking: "What courses does KLU offer?" or "Tell me about placements"</p>
        <p><small>Backend Status: <span id="backend-status">Checking...</span></small></p>
    `;
    chatBox.appendChild(welcomeMessage);
    
    // Scroll to bottom
    chatBox.scrollTop = chatBox.scrollHeight;
}

// SIMPLE backend connection check
async function checkBackendConnection() {
    const statusElement = document.getElementById('backend-status');
    if (!statusElement) return false;
    
    try {
        console.log("🔍 Checking backend connection...");
        
        const response = await fetch('http://localhost:5000/api/health');
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        statusElement.innerHTML = '<span style="color: green;">✅ Connected</span>';
        console.log('✅ Backend connected:', data);
        
        showNotification('Backend connected successfully!', 'success');
        return true;
    } catch (error) {
        statusElement.innerHTML = '<span style="color: red;">❌ Not Connected</span>';
        console.error('❌ Backend connection failed:', error);
        showNotification('Backend connection failed. Please ensure server is running on port 5000.', 'error');
        return false;
    }
}

// Show notification
function showNotification(message, type) {
    // Remove existing notification
    const existingNotification = document.querySelector('.notification');
    if (existingNotification) {
        existingNotification.remove();
    }
    
    const notification = document.createElement('div');
    notification.className = `alert alert-${type === 'success' ? 'success' : 'danger'} notification`;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 10000;
        max-width: 300px;
    `;
    notification.innerHTML = `
        <div class="d-flex align-items-center">
            <i class="bi bi-${type === 'success' ? 'check-circle' : 'exclamation-triangle'} me-2"></i>
            <span>${message}</span>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

// Handle Enter key
function handleEnter(e) {
    if (e.key === 'Enter') {
        sendMessage();
    }
}

// SIMPLIFIED Send message function
async function sendMessage() {
    const input = document.getElementById('user-input');
    const chatBox = document.getElementById('chat-box');
    const message = input.value.trim();

    if (!message || currentView !== 'ask') return;

    // Remove welcome message if it exists
    const welcomeMsg = chatBox.querySelector('.welcome-message');
    if (welcomeMsg) {
        welcomeMsg.remove();
    }

    // User message with timestamp
    const timestamp = new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: true });
    const userDiv = document.createElement('div');
    userDiv.className = 'message user-message';
    userDiv.innerHTML = `
        <div>${message}</div>
        <div class="message-timestamp">${timestamp}</div>
    `;
    chatBox.appendChild(userDiv);

    input.value = '';
    input.disabled = true;

    // Scroll to bottom
    chatBox.scrollTop = chatBox.scrollHeight;

    // Show typing indicator
    const typingDiv = document.createElement('div');
    typingDiv.className = 'typing-indicator';
    typingDiv.id = 'typing-indicator';
    typingDiv.innerHTML = `
        <span class="me-2">Thinking</span>
        <div class="typing-dots">
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
        </div>
    `;
    chatBox.appendChild(typingDiv);
    chatBox.scrollTop = chatBox.scrollHeight;

    try {
        console.log("📤 Sending message to backend:", message);
        
        const response = await fetch('http://localhost:5000/api/ask', {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query: message })
        });
        
        console.log("📥 Response status:", response.status);
        
        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }
        
        const data = await response.json();
        console.log('✅ Bot response data:', data);
        
        // Remove typing indicator
        const typingIndicator = document.getElementById('typing-indicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }

        // Get bot response - handle different response structures
        let botResponse = "I understand your question. How can I assist you with KLU information?";
        
        if (data.data && data.data.response) {
            botResponse = data.data.response;
        } else if (data.response) {
            botResponse = data.response;
        } else if (data.message) {
            botResponse = data.message;
        }
        
        // Ensure botResponse is a string and not an object
        if (typeof botResponse === 'object') {
            console.warn('⚠️ Bot response is an object, converting to string:', botResponse);
            botResponse = JSON.stringify(botResponse, null, 2);
        } else if (typeof botResponse !== 'string') {
            console.warn('⚠️ Bot response is not a string, converting:', typeof botResponse, botResponse);
            botResponse = String(botResponse);
        }
        
        // Format the response with proper line breaks and spacing
        botResponse = botResponse
            .replace(/\\n/g, '\n')
            .replace(/\n\n+/g, '\n\n')
            .trim();

        // custom preprocessing for verbose reports (e.g., voice analysis)
        function preprocessBotResponse(text) {
            // Normalize spacing
            text = text.replace(/\r/g, '');

            // sections to convert into markdown headings
            // heading definitions with optional icons (icons are prepended if not already present)
            const headMap = [
                {key: 'Summary', level: 2, icon: '📋'},
                {key: 'Voice Analysis Report', level: 2, icon: '📄'},
                {key: 'Report Information', level: 3, icon: '📑'},
                {key: 'Key Findings', level: 3, icon: '🔍'},
                {key: 'Topics', level: 3, icon: '📌'},
                {key: 'Important Keywords', level: 3, icon: '🔑'},
                {key: 'Complete Transcript', level: 3, icon: '📋'}
            ];

            headMap.forEach(item => {
                const sec = item.key;
                const hashes = '#'.repeat(item.level);
                const icon = item.icon ? item.icon + ' ' : '';
                const re = new RegExp(sec.replace(/[.*+?^${}()|[\\]\\]/g, '\\\\$&'), 'g');
                // add heading with newlines before *and* after it
                text = text.replace(re, '\n' + hashes + ' ' + icon + sec + '\n');
            });

            // **NEW: Convert numbered sections to markdown headings**
            // e.g., "1 Core Features  Add a new task  Edit..." becomes "### Core Features\n- Add a new task\n- Edit..."
            text = text.replace(/(\d+)\s+([A-Z][^\n]*?)(?=\s{2,}|$|\()/g, (match, num, title) => {
                // return heading with newline
                return '\n### ' + title.trim() + '\n';
            });

            // **NEW: Convert parenthetical notes into sub-headings if they describe a section**
            // e.g., "(To -Do App)" becomes "- To -Do App"
            text = text.replace(/\((.*?)\)/g, (match, content) => {
                // if parenthetical looks like it's describing purpose/objective, convert to bullet
                if (content.length < 100) {
                    return '- ' + content.trim();
                }
                return match;
            });

            // **NEW: Group content after headings that looks like list items**
            // Look for heading followed by multiple space-separated words and convert to bullets
            text = text.replace(/(^###[^\n]+\n)([A-Z][^\n]{20,})/gm, (match, heading, content) => {
                // split on common delimiters (double spaces, 'and', commas)
                const items = content
                    .split(/\s{2,}(?=[A-Z])|\s+and\s+|, /)
                    .map(item => item.trim())
                    .filter(item => item.length > 2 && !item.startsWith('#'))
                    .map(item => '- ' + item);
                
                if (items.length > 1) {
                    return heading + items.join('\n') + '\n';
                }
                return match;
            });

            // **EXISTING: convert comma-separated lists after certain headings into markdown bullets**
            text = text.replace(/### Topics[\s\n]*([^\n]+)/i, (m, list) => {
                const items = list.split(/,\s*/).map(i=>`- ${i.trim()}`).join('\n');
                return '### Topics\n' + items;
            });
            text = text.replace(/### Important Keywords[\s\n]*([^\n]+)/i, (m, list) => {
                const items = list.split(/,\s*/).map(i=>`- ${i.trim()}`).join('\n');
                return '### Important Keywords\n' + items;
            });

            // break long sentences that run together for readability
            text = text.replace(/\. (?=[A-Z])/g, '.\n');
            
            // convert report info lines into bullet list
            text = text.replace(/### Report Information[\s\n]*([^\n]+)/i, (m, block) => {
                // split on double spaces or phrases
                const items = block.split(/\s{2,}|(?=Word count)|(?=Sentences)|(?=Reading time)|(?=Sentiment)|(?=Characters)/g)
                    .map(i => i.trim())
                    .filter(Boolean)
                    .map(i => `- ${i}`)
                    .join('\n');
                return '### Report Information\n' + items;
            });

            // aggressive cleanup of all asterisks
            text = text.replace(/\*/g, ''); // remove ALL asterisks
            
            // cleanup parentheses that got mixed in during parsing
            text = text.replace(/\(\s*-\s*\)/g, '-');
            text = text.replace(/\s*-\s*\)\s*/g, '\n');
            
            // remove any leading numbers from lines (already converted to headings)
            text = text.replace(/^(\d+)\s+(?=[A-Z])/gm, '');
            
            return text.trim();
        }

        botResponse = preprocessBotResponse(botResponse);
        
        console.log('📝 Final bot response:', botResponse);
        
        // convert markdown to HTML using marked, then sanitize with DOMPurify
        let botHtml;
        if (typeof marked !== 'undefined') {
            try {
                botHtml = marked.parse(botResponse);
            } catch (e) {
                console.warn('⚠️ Markdown parsing failed, falling back to escaped text', e);
                botHtml = botResponse
                    .replace(/&/g, '&amp;')
                    .replace(/</g, '&lt;')
                    .replace(/>/g, '&gt;')
                    .replace(/\n/g, '<br>');
            }
        } else {
            // marked library not loaded, just escape
            botHtml = botResponse
                .replace(/&/g, '&amp;')
                .replace(/</g, '&lt;')
                .replace(/>/g, '&gt;')
                .replace(/\n/g, '<br>');
        }
        // sanitize HTML output
        if (typeof DOMPurify !== 'undefined') {
            botHtml = DOMPurify.sanitize(botHtml);
        }
        
        // Bot response with timestamp
        const botDiv = document.createElement('div');
        botDiv.className = 'message bot-message';
        botDiv.innerHTML = `
            <div class="bot-text">${botHtml}</div>
            <div class="message-timestamp">${new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: true })}</div>
        `;
        chatBox.appendChild(botDiv);
        
        // Add to history
        addToHistory(message, botResponse);
        
    } catch (error) {
        console.error('❌ Fetch Error:', error);
        
        // Remove typing indicator
        const typingIndicator = document.getElementById('typing-indicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
        
        const errorDiv = document.createElement('div');
        errorDiv.className = 'message bot-message';
        errorDiv.style.background = 'linear-gradient(45deg, #ff6b6b, #ee5a24)';
        
        let errorMessage = 'Sorry, I encountered an error. Please try again.';
        if (error.message.includes('Failed to fetch')) {
            errorMessage = 'Cannot connect to backend server. Please ensure the backend is running on port 5000.';
        }
        
        errorDiv.innerHTML = `
            <div>${errorMessage}</div>
            <div class="message-timestamp">${new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: true })}</div>
        `;
        chatBox.appendChild(errorDiv);
        
        // Add to history even if there's an error
        addToHistory(message, 'Error: Could not process request');
        
        // Re-check connection
        checkBackendConnection();
    } finally {
        input.disabled = false;
        input.focus();
        chatBox.scrollTop = chatBox.scrollHeight;
    }
}

// Toggle sidebar function
function switchView(viewName) {
    console.log('🔄 Switching to view:', viewName);
    
    // Hide all views
    document.querySelectorAll('.view-content').forEach(view => {
        view.style.display = 'none';
        view.classList.remove('active');
    });
    
    // Remove active class from all nav links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });
    
    // COMPLETELY hide ALL voice-related elements when not in voice view
    if (viewName !== 'voice') {
        // Hide voice recording status
        const voiceStatus = document.getElementById('voice-status');
        if (voiceStatus) {
            voiceStatus.style.display = 'none';
        }
        
        // Hide voice transcript container completely
        const transcriptContainer = document.querySelector('.voice-transcript-container');
        if (transcriptContainer) {
            transcriptContainer.style.display = 'none';
        }
        
        // Hide voice main section
        const voiceMain = document.querySelector('.voice-main');
        if (voiceMain) {
            voiceMain.style.display = 'none';
        }
        
        // Stop any ongoing voice recording
        if (window.voiceManager && window.voiceManager.isRecording) {
            window.voiceManager.stopRecording();
        }
    }
    
    // Hide ALL chat-related elements when not in ask view
    if (viewName !== 'ask') {
        // Hide chat input and related elements
        const chatInput = document.getElementById('user-input');
        if (chatInput) {
            chatInput.parentElement.style.display = 'none';
        }
    }
    
    // Hide ALL history-related elements when not in history view
    if (viewName !== 'history') {
        // Hide history container
        const historyContainer = document.getElementById('history-container');
        if (historyContainer) {
            historyContainer.style.display = 'none';
        }
    }
    
    // Show selected view
    const selectedView = document.getElementById(viewName + '-view');
    if (selectedView) {
        selectedView.style.display = 'block';
        selectedView.classList.add('active');
        console.log('✅ View found and displayed:', viewName);
    } else {
        console.error('❌ View not found:', viewName + '-view');
        return;
    }
    
    // Add active class to selected nav link
    const activeLinks = document.querySelectorAll(`[onclick*="switchView('${viewName}')"]`);
    activeLinks.forEach(link => {
        link.classList.add('active');
    });
    
    // Load view-specific content
    if (viewName === 'history') {
        console.log('📚 Loading chat history...');
        loadChatHistory();
        // Show history container
        const historyContainer = document.getElementById('history-container');
        if (historyContainer) {
            historyContainer.style.display = 'block';
        }
        // Ensure ALL voice elements are hidden in history view
        const voiceElements = [
            '.voice-transcript-container',
            '.voice-main',
            '#voice-status',
            '.voice-header',
            '.voice-title',
            '.voice-subtitle',
            '.voice-content'
        ];
        voiceElements.forEach(selector => {
            const element = document.querySelector(selector);
            if (element) {
                element.style.display = 'none';
                console.log(' Hiding voice element in history:', selector);
                console.log('🙈 Hiding voice element in history:', selector);
            }
        });
        // Also hide the entire voice view container to be sure
        const voiceView = document.getElementById('voice-view');
        if (voiceView) {
            voiceView.style.display = 'none';
            console.log('🙈 Hiding voice view container in history');
        }
    } else if (viewName === 'voice') {
        console.log('🎤 Voice view loaded');
        // Initialize voice manager if needed
        if (!window.voiceManager) {
            console.log('🔧 Initializing voice manager...');
            // Voice manager will be initialized by voice.js
        }
        // Show ALL voice elements properly
        const voiceElements = [
            '.voice-transcript-container',
            '.voice-main',
            '.voice-header',
            '.voice-title',
            '.voice-subtitle',
            '.voice-content'
        ];
        voiceElements.forEach(selector => {
            const element = document.querySelector(selector);
            if (element) {
                element.style.display = '';
                if (selector === '.voice-header' || selector === '.voice-title' || selector === '.voice-subtitle') {
                    element.style.display = 'block';
                } else {
                    element.style.display = 'block';
                }
                console.log('👁️ Showing voice element:', selector);
            }
        });
        // Ensure voice view container is visible
        const voiceView = document.getElementById('voice-view');
        if (voiceView) {
            voiceView.style.display = 'block';
            console.log('👁️ Showing voice view container');
        }
        // Reset voice button states
        const recordBtn = document.getElementById('voice-record-btn');
        const stopBtn = document.getElementById('voice-stop-btn');
        const voiceMic = document.getElementById('voice-mic');
        
        if (recordBtn) {
            recordBtn.style.display = 'inline-flex';
            console.log('👁️ Showing record button');
        }
        if (stopBtn) {
            stopBtn.style.display = 'none';
            console.log('🙈 Hiding stop button');
        }
        if (voiceMic) {
            voiceMic.classList.remove('recording');
            console.log('🎤 Reset mic icon');
        }
    } else if (viewName === 'ask') {
        console.log('💬 Chat view loaded');
        // Show chat input
        const chatInput = document.getElementById('user-input');
        if (chatInput) {
            chatInput.parentElement.style.display = 'flex';
        }
        // Ensure ALL voice elements are hidden including header
        const voiceElements = [
            '.voice-transcript-container',
            '.voice-main',
            '#voice-status',
            '.voice-header',
            '.voice-title',
            '.voice-subtitle',
            '.voice-content'
        ];
        voiceElements.forEach(selector => {
            const element = document.querySelector(selector);
            if (element) {
                element.style.display = 'none';
                console.log('  Hiding voice element:', selector);
            }
        });
        // Also hide the entire voice view container to be sure
        const voiceView = document.getElementById('voice-view');
        if (voiceView) {
            voiceView.style.display = 'none';
            console.log('🙈 Hiding voice view container');
        }
        // Initialize chat if needed
        setTimeout(() => {
            showWelcomeMessage();
            checkBackendConnection();
        }, 100);
    }
    
    currentView = viewName;
}

// View functions
function showImagineView() {
    console.log('Imagine view selected');
    showNotification('Image generation feature coming soon!', 'info');
}

function showProjectsView() {
    console.log('Projects view selected');
    showNotification('File upload feature coming soon!', 'info');
}

function showHistoryView() {
    console.log('History view selected');
    showNotification('History feature coming soon!', 'info');
}

// History functions
function loadHistoryFromStorage() {
    const savedHistory = localStorage.getItem('conversationHistory');
    if (savedHistory) {
        conversationHistory = JSON.parse(savedHistory);
    }
}

function saveHistoryToStorage() {
    localStorage.setItem('conversationHistory', JSON.stringify(conversationHistory));
}

function addToHistory(userMessage, botResponse) {
    const timestamp = new Date();
    const historyEntry = {
        id: Date.now(),
        userMessage: userMessage,
        botResponse: botResponse,
        timestamp: timestamp,
        dateString: timestamp.toLocaleDateString(),
        timeString: timestamp.toLocaleTimeString(),
        title: userMessage.length > 30 ? userMessage.substring(0, 30) + '...' : userMessage
    };
    
    conversationHistory.unshift(historyEntry);
    if (conversationHistory.length > 50) {
        conversationHistory = conversationHistory.slice(0, 50);
    }
    
    saveHistoryToStorage();
}

// Load chat history function
async function loadChatHistory() {
    const historyContainer = document.getElementById('history-container');
    
    if (!historyContainer) {
        console.error('❌ History container not found');
        return;
    }
    
    try {
        // Load history from localStorage
        loadHistoryFromStorage();
        
        if (conversationHistory.length === 0) {
            historyContainer.innerHTML = `
                <div class="text-center text-muted py-5">
                    <div class="mb-3">
                        <i class="bi bi-clock-history" style="font-size: 4rem; opacity: 0.3;"></i>
                    </div>
                    <h5 class="mb-2">No chat history available yet</h5>
                    <p class="mb-0">Start a conversation to see your history here.</p>
                    <small class="text-muted">Your conversations are automatically saved.</small>
                </div>
            `;
            return;
        }
        
        // Display history with improved layout
        let historyHTML = '<div class="history-list">';
        
        conversationHistory.forEach(entry => {
            historyHTML += `
                <div class="history-item card bg-dark text-white" onclick="loadHistoryEntry(${entry.id})">
                    <div class="card-body">
                        <div class="d-flex justify-content-between align-items-start mb-2">
                            <h6 class="card-title mb-1">${entry.title}</h6>
                            <small class="text-muted">${entry.timeString}</small>
                        </div>
                        <div class="text-muted small mb-2">
                            <i class="bi bi-calendar3 me-1"></i>${entry.dateString}
                        </div>
                        <div class="history-preview">
                            <div class="user-msg small mb-1">
                                <strong>You:</strong> ${entry.userMessage.substring(0, 120)}${entry.userMessage.length > 120 ? '...' : ''}
                            </div>
                            <div class="bot-msg small">
                                <strong>Bot:</strong> ${entry.botResponse.substring(0, 120)}${entry.botResponse.length > 120 ? '...' : ''}
                            </div>
                        </div>
                    </div>
                </div>
            `;
        });
        
        historyHTML += '</div>';
        historyContainer.innerHTML = historyHTML;
        
        console.log(`✅ Loaded ${conversationHistory.length} history entries`);
        
    } catch (error) {
        console.error('❌ Error loading chat history:', error);
        historyContainer.innerHTML = `
            <div class="text-center text-danger py-5">
                <div class="mb-3">
                    <i class="bi bi-exclamation-triangle" style="font-size: 4rem; opacity: 0.3;"></i>
                </div>
                <h5 class="mb-2">Failed to load chat history</h5>
                <p class="mb-0">Please try refreshing the page.</p>
                <small class="text-muted">Error: ${error.message}</small>
            </div>
        `;
    }
}

// Clear history function
function clearHistory() {
    if (confirm('Are you sure you want to clear all chat history? This action cannot be undone.')) {
        conversationHistory = [];
        saveHistoryToStorage();
        loadChatHistory();
        showNotification('Chat history cleared successfully', 'success');
    }
}

// Load specific history entry
function loadHistoryEntry(entryId) {
    const entry = conversationHistory.find(item => item.id === entryId);
    if (entry) {
        // Switch to chat view
        switchView('ask');
        
        // Load the conversation into chat
        setTimeout(() => {
            const chatBox = document.getElementById('chat-box');
            if (chatBox) {
                // Clear existing messages
                chatBox.innerHTML = '';
                
                // Add the historical messages
                const userDiv = document.createElement('div');
                userDiv.className = 'message user-message';
                userDiv.innerHTML = `
                    <div>${entry.userMessage}</div>
                    <div class="message-timestamp">${entry.timeString}</div>
                `;
                chatBox.appendChild(userDiv);
                
                const botDiv = document.createElement('div');
                botDiv.className = 'message bot-message';
                // render markdown in history entry and sanitize
                let historyHtml;
                if (typeof marked !== 'undefined') {
                    try {
                        historyHtml = marked.parse(entry.botResponse);
                    } catch (e) {
                        console.warn('⚠️ Markdown parse failed in history entry, using escaped text', e);
                        historyHtml = entry.botResponse
                            .replace(/&/g, '&amp;')
                            .replace(/</g, '&lt;')
                            .replace(/>/g, '&gt;')
                            .replace(/\n/g, '<br>');
                    }
                } else {
                    historyHtml = entry.botResponse
                        .replace(/&/g, '&amp;')
                        .replace(/</g, '&lt;')
                        .replace(/>/g, '&gt;')
                        .replace(/\n/g, '<br>');
                }
                if (typeof DOMPurify !== 'undefined') {
                    historyHtml = DOMPurify.sanitize(historyHtml);
                }

                botDiv.innerHTML = `
                    <div class="bot-text">${historyHtml}</div>
                    <div class="message-timestamp">${entry.timeString}</div>
                `;
                chatBox.appendChild(botDiv);
                
                chatBox.scrollTop = chatBox.scrollHeight;
            }
        }, 100);
    }
}