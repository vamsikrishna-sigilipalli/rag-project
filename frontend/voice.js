// Voice Recording and Speech-to-Text Functionality
class VoiceManager {
    constructor() {
        this.isRecording = false;
        this.isVoiceModeRecording = false;
        this.recognition = null;
        this.voiceModeRecognition = null;
        this.mediaRecorder = null;
        this.voiceModeMediaRecorder = null;
        this.audioChunks = [];
        this.voiceModeAudioChunks = [];
        this.currentTranscript = '';
        this.setupSpeechRecognition();
    }

    setupSpeechRecognition() {
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            
            // Chat mode recognition
            this.recognition = new SpeechRecognition();
            this.setupRecognitionHandlers(this.recognition, 'chat');
            
            // Voice mode recognition
            this.voiceModeRecognition = new SpeechRecognition();
            this.setupRecognitionHandlers(this.voiceModeRecognition, 'voiceMode');
        } else {
            console.error('Speech recognition not supported');
            alert('Speech recognition is not supported in your browser. Please try Chrome or Edge.');
        }
    }

    setupRecognitionHandlers(recognition, mode) {
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.lang = 'en-US';

        recognition.onstart = () => {
            console.log(`${mode} voice recognition started`);
            if (mode === 'voiceMode') {
                this.updateVoiceModeUI('recording');
            } else {
                this.updateVoiceStatus('Listening...', 'listening');
            }
        };

        recognition.onresult = (event) => {
            let finalTranscript = '';
            let interimTranscript = '';

            for (let i = event.resultIndex; i < event.results.length; i++) {
                const transcript = event.results[i][0].transcript;
                if (event.results[i].isFinal) {
                    finalTranscript += transcript + ' ';
                } else {
                    interimTranscript += transcript;
                }
            }

            if (mode === 'voiceMode') {
                // Handle voice mode transcript
                if (finalTranscript) {
                    this.currentTranscript += finalTranscript;
                    this.updateVoiceTranscript(this.currentTranscript);
                    this.saveTranscript(finalTranscript, 'final');
                    this.generateAndUpdateSummary();
                }
                
                if (interimTranscript) {
                    this.updateVoiceModeUI('listening', interimTranscript);
                }
            } else {
                // Handle chat mode transcript
                const inputField = document.getElementById('user-input');
                if (finalTranscript) {
                    inputField.value += finalTranscript;
                    this.saveTranscript(finalTranscript, 'final');
                }
                
                if (interimTranscript) {
                    this.updateVoiceStatus(`Listening: ${interimTranscript}`, 'listening');
                }
            }
        };

        recognition.onerror = (event) => {
            console.error(`${mode} speech recognition error:`, event.error);
            if (mode === 'voiceMode') {
                this.updateVoiceModeUI('error', event.error);
            } else {
                this.updateVoiceStatus(`Error: ${event.error}`, 'error');
            }
            this.stopVoiceRecording();
        };

        recognition.onend = () => {
            console.log(`${mode} voice recognition ended`);
            const isRecording = mode === 'voiceMode' ? this.isVoiceModeRecording : this.isRecording;
            if (isRecording) {
                // Restart recognition if still recording
                setTimeout(() => {
                    if (isRecording) {
                        recognition.start();
                    }
                }, 100);
            }
        };
    }

    async toggleVoiceRecording() {
        if (this.isRecording) {
            this.stopVoiceRecording();
        } else {
            await this.startVoiceRecording();
        }
    }

    async startVoiceRecording() {
        try {
            this.isRecording = true;
            this.audioChunks = [];

            // Start speech recognition
            if (this.recognition) {
                this.recognition.start();
            }

            // Start audio recording
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            this.mediaRecorder = new MediaRecorder(stream);
            
            this.mediaRecorder.ondataavailable = (event) => {
                this.audioChunks.push(event.data);
            };

            this.mediaRecorder.onstop = () => {
                const audioBlob = new Blob(this.audioChunks, { type: 'audio/wav' });
                this.saveAudioRecording(audioBlob);
            };

            this.mediaRecorder.start();

            // Update UI
            document.getElementById('voice-btn').classList.remove('btn-secondary');
            document.getElementById('voice-btn').classList.add('btn-danger');
            document.getElementById('voice-icon').className = 'bi bi-mic-fill';
            document.getElementById('voice-status').style.display = 'block';

        } catch (error) {
            console.error('Error starting voice recording:', error);
            this.updateVoiceStatus('Microphone access denied', 'error');
            this.isRecording = false;
        }
    }

    stopVoiceRecording() {
        this.isRecording = false;

        // Stop speech recognition
        if (this.recognition) {
            this.recognition.stop();
        }

        // Stop audio recording
        if (this.mediaRecorder && this.mediaRecorder.state !== 'inactive') {
            this.mediaRecorder.stop();
            this.mediaRecorder.stream.getTracks().forEach(track => track.stop());
        }

        // Update UI
        document.getElementById('voice-btn').classList.remove('btn-danger');
        document.getElementById('voice-btn').classList.add('btn-secondary');
        document.getElementById('voice-icon').className = 'bi bi-mic';
        document.getElementById('voice-status').style.display = 'none';
    }

    // Voice Mode Functions
    async startVoiceModeRecording() {
        try {
            this.isVoiceModeRecording = true;
            this.currentTranscript = '';
            this.voiceModeAudioChunks = [];

            // Reset download button state
            this.disableDownloadButton();

            // Load existing PDF reports when starting
            loadPdfReports();

            // Start speech recognition
            if (this.voiceModeRecognition) {
                this.voiceModeRecognition.start();
            }

            // Start audio recording
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            this.voiceModeMediaRecorder = new MediaRecorder(stream);
            
            this.voiceModeMediaRecorder.ondataavailable = (event) => {
                this.voiceModeAudioChunks.push(event.data);
            };

            this.voiceModeMediaRecorder.onstop = () => {
                const audioBlob = new Blob(this.voiceModeAudioChunks, { type: 'audio/wav' });
                this.saveAudioRecording(audioBlob);
            };

            this.voiceModeMediaRecorder.start();

            // Update UI
            document.getElementById('voice-record-btn').style.display = 'none';
            document.getElementById('voice-stop-btn').style.display = 'inline-block';
            document.getElementById('voice-mic').classList.add('recording');

        } catch (error) {
            console.error('Error starting voice mode recording:', error);
            this.updateVoiceModeUI('error', 'Microphone access denied');
            this.isVoiceModeRecording = false;
        }
    }

    stopVoiceModeRecording() {
        this.isVoiceModeRecording = false;

        // Stop speech recognition
        if (this.voiceModeRecognition) {
            this.voiceModeRecognition.stop();
        }

        // Stop audio recording
        if (this.voiceModeMediaRecorder && this.voiceModeMediaRecorder.state !== 'inactive') {
            this.voiceModeMediaRecorder.stop();
            this.voiceModeMediaRecorder.stream.getTracks().forEach(track => track.stop());
        }

        // Save the complete transcript when recording stops
        if (this.currentTranscript.trim()) {
            console.log('🎯 Saving complete transcript:', this.currentTranscript);
            this.saveTranscript(this.currentTranscript, 'final');
            this.generateAndUpdateSummary();
        }

        // Update UI
        document.getElementById('voice-record-btn').style.display = 'inline-block';
        document.getElementById('voice-stop-btn').style.display = 'none';
        document.getElementById('voice-mic').classList.remove('recording');
        this.updateVoiceModeUI('stopped');
    }

    updateVoiceModeUI(status, interimText = '') {
        const micIcon = document.getElementById('voice-mic');
        
        switch(status) {
            case 'recording':
                micIcon.style.color = '#dc3545';
                break;
            case 'listening':
                if (interimText) {
                    console.log('Voice mode interim:', interimText);
                }
                break;
            case 'error':
                micIcon.style.color = '#ffc107';
                break;
            case 'stopped':
                micIcon.style.color = '#7e95da';
                break;
        }
    }

    updateVoiceTranscript(transcript) {
        const transcriptDiv = document.getElementById('voice-transcript');
        if (transcriptDiv) {
            if (transcript && transcript.trim().length > 0) {
                // Display the actual transcript without the placeholder
                // Escape HTML characters and wrap in a properly formatted div
                const escapeHtml = (text) => {
                    const div = document.createElement('div');
                    div.textContent = text;
                    return div.innerHTML;
                };
                
                transcriptDiv.innerHTML = `<div style="width: 100%; text-align: left;">${escapeHtml(transcript)}</div>`;
                transcriptDiv.style.alignItems = 'flex-start';
                transcriptDiv.style.justifyContent = 'flex-start';
                transcriptDiv.style.paddingTop = '15px';
                transcriptDiv.style.whiteSpace = 'normal';
            } else {
                // Show placeholder when empty
                transcriptDiv.innerHTML = `
                    <div class="transcript-placeholder">
                        <i class="bi bi-mic"></i>
                        <p>Your spoken text will appear here in real-time...</p>
                    </div>
                `;
                transcriptDiv.style.alignItems = 'center';
                transcriptDiv.style.justifyContent = 'center';
                transcriptDiv.style.paddingTop = '12px';
                transcriptDiv.style.whiteSpace = 'normal';
            }
            
            // Enable save button if there's content
            if (transcript && transcript.trim().length > 10) {
                this.enableSaveButton();
            }
        }
    }

    async generateAndUpdateSummary() {
        if (!this.currentTranscript.trim()) return;
        
        console.log('🎯 Generating summary for:', this.currentTranscript);
        
        try {
            const response = await this.summarizeAnswer(this.currentTranscript);
            console.log('📊 Analysis response:', response);
            
            if (response && response.analysis) {
                this.displayIntelligentAnalysis(response.analysis);
                // this.displaySummary(response.summary);  // Summary display disabled
            } else {
                console.error('❌ No analysis in response');
            }
        } catch (error) {
            console.error('❌ Error generating summary:', error);
        }
    }

    displayIntelligentAnalysis(analysis) {
        console.log('🎨 Displaying analysis:', analysis);
        
        // Display in the summary box (right side)
        this.displaySummaryBox(analysis);
    }

    displaySummaryBox(analysis) {
        const summaryBox = document.getElementById('voice-summary-box');
        if (!summaryBox) return;

        let summaryContent = '<div class="summary-content">';

        // Keywords section
        if (analysis.keywords && analysis.keywords.length > 0) {
            summaryContent += `
                <div class="key-points-section">
                    <h6><i class="bi bi-tags"></i>Keywords</h6>
                    <div class="keywords-container">
                        ${analysis.keywords.slice(0, 10).map(keyword => 
                            `<span class="keyword-tag">${keyword}</span>`
                        ).join('')}
                    </div>
                </div>
            `;
        }

        // Topics section
        if (analysis.topics && analysis.topics.length > 0) {
            summaryContent += `
                <div class="key-points-section">
                    <h6><i class="bi bi-bookmark"></i>Topics</h6>
                    <div class="topics-container">
                        ${analysis.topics.slice(0, 8).map(topic => 
                            `<span class="topic-tag">${topic}</span>`
                        ).join('')}
                    </div>
                </div>
            `;
        }

        // Action items section
        if (analysis.action_items && analysis.action_items.length > 0) {
            summaryContent += `
                <div class="key-points-section">
                    <h6><i class="bi bi-check2-square"></i>Action Items</h6>
                    <div class="key-points-list">
                        ${analysis.action_items.slice(0, 5).map(item => 
                            `<div class="key-point-item">✓ ${item}</div>`
                        ).join('')}
                    </div>
                </div>
            `;
        }

        // Questions section
        if (analysis.questions && analysis.questions.length > 0) {
            summaryContent += `
                <div class="key-points-section">
                    <h6><i class="bi bi-question-circle"></i>Questions Raised</h6>
                    <div class="key-points-list">
                        ${analysis.questions.slice(0, 3).map(q => 
                            `<div class="key-point-item">❓ ${q}</div>`
                        ).join('')}
                    </div>
                </div>
            `;
        }

        // Key findings section
        if (analysis.names || analysis.dates || analysis.emails) {
            summaryContent += '<div class="key-points-section"><h6><i class="bi bi-search"></i>Key Findings</h6><div class="key-points-list">';
            
            if (analysis.names && analysis.names.length > 0) {
                summaryContent += `<div class="key-point-item"><strong>Names:</strong> ${analysis.names.join(', ')}</div>`;
            }
            if (analysis.dates && analysis.dates.length > 0) {
                summaryContent += `<div class="key-point-item"><strong>Dates:</strong> ${analysis.dates.join(', ')}</div>`;
            }
            if (analysis.emails && analysis.emails.length > 0) {
                summaryContent += `<div class="key-point-item"><strong>Emails:</strong> ${analysis.emails.length} found</div>`;
            }
            
            summaryContent += '</div></div>';
        }

        summaryContent += '</div>';
        summaryBox.innerHTML = summaryContent;

        // Store the analysis data for keyword download
        summaryBox.dataset.analysisData = JSON.stringify(analysis);

        // Enable download buttons
        this.enableDownloadButtons();
    }

    displaySummary(summary) {
        console.log('📝 Displaying summary:', summary);
        const summaryContent = document.getElementById('voice-summary-content');
        if (summaryContent) {
            summaryContent.innerHTML = `
                <div class="summary-text">
                    <i class="bi bi-lightning-charge-fill text-warning me-2"></i>
                    ${summary}
                </div>
            `;
        }
    }

    updateVoiceStatus(text, status) {
        const statusElement = document.getElementById('voice-status-text');
        const indicatorElement = document.querySelector('.recording-indicator');
        
        if (statusElement) {
            statusElement.textContent = text;
        }

        if (indicatorElement) {
            indicatorElement.className = `recording-indicator me-2 status-${status}`;
        }
    }

    async saveAudioRecording(audioBlob) {
        try {
            const formData = new FormData();
            formData.append('audio', audioBlob, 'recording.wav');
            
            const response = await fetch('http://localhost:5000/api/save-voice-recording', {
                method: 'POST',
                body: formData
            });
            
            if (response.ok) {
                console.log('Audio recording saved successfully');
            } else {
                console.error('Failed to save audio recording');
            }
        } catch (error) {
            console.error('Error saving audio recording:', error);
        }
    }

    async saveTranscript(text, type) {
        try {
            const response = await fetch('http://localhost:5000/api/save-transcript', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    text: text,
                    type: type,
                    timestamp: new Date().toISOString()
                })
            });
            
            if (response.ok) {
                console.log('Transcript saved successfully');
                const result = await response.json();
                if (result.analysis && result.intelligent_summary) {
                    this.displayIntelligentAnalysis(result.analysis);
                    // this.displaySummary(result.intelligent_summary);  // Summary display disabled
                    // Enable download button and update text
                    this.enableDownloadButton(result.pdf_filename);
                    // Load PDF reports after saving
                    loadPdfReports();
                }
            } else {
                console.error('Failed to save transcript');
            }
        } catch (error) {
            console.error('Error saving transcript:', error);
        }
    }

    enableDownloadButtons() {
        const downloadKeywordsBtn = document.getElementById('btn-download-keywords');
        const downloadReportBtn = document.getElementById('btn-download-report');
        const downloadStatusText = document.getElementById('download-status-text');
        
        if (downloadKeywordsBtn && downloadReportBtn) {
            downloadKeywordsBtn.disabled = false;
            downloadReportBtn.disabled = false;
            
            if (downloadStatusText) {
                downloadStatusText.textContent = 'Downloads ready! Extract keywords or save full report.';
                downloadStatusText.classList.add('active');
            }
        }
    }

    enableDownloadButton(pdfFilename) {
        const downloadReportBtn = document.getElementById('btn-download-report');
        const downloadKeywordsBtn = document.getElementById('btn-download-keywords');
        const downloadStatusText = document.getElementById('download-status-text');
        
        if (downloadReportBtn && downloadKeywordsBtn) {
            downloadReportBtn.disabled = false;
            downloadKeywordsBtn.disabled = false;
            downloadReportBtn.dataset.pdfFilename = pdfFilename;
            
            if (downloadStatusText) {
                downloadStatusText.textContent = 'Report ready! Download keywords or full report.';
                downloadStatusText.classList.add('active');
            }
            
            // Add pulse animation to draw attention
            downloadReportBtn.style.animation = 'pulse 2s infinite';
            setTimeout(() => {
                downloadReportBtn.style.animation = '';
            }, 4000);
        }
    }

    enableSaveButton() {
        const downloadKeywordsBtn = document.getElementById('btn-download-keywords');
        const downloadReportBtn = document.getElementById('btn-download-report');
        const downloadStatusText = document.getElementById('download-status-text');
        
        if (downloadKeywordsBtn && downloadReportBtn) {
            downloadKeywordsBtn.disabled = false;
            downloadReportBtn.disabled = false;
            
            if (downloadStatusText) {
                downloadStatusText.textContent = 'Ready to save and download!';
                downloadStatusText.classList.add('active');
            }
        }
    }

    disableDownloadButton() {
        const downloadKeywordsBtn = document.getElementById('btn-download-keywords');
        const downloadReportBtn = document.getElementById('btn-download-report');
        const downloadStatusText = document.getElementById('download-status-text');
        
        if (downloadKeywordsBtn && downloadReportBtn) {
            downloadKeywordsBtn.disabled = true;
            downloadReportBtn.disabled = true;
            
            if (downloadStatusText) {
                downloadStatusText.textContent = 'Start speaking to see key points and enable downloads';
                downloadStatusText.classList.remove('active');
            }
        }
    }

    async summarizeAnswer(answerText) {
        try {
            const response = await fetch('http://localhost:5000/api/summarize-answer', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    text: answerText
                })
            });
            
            if (response.ok) {
                const result = await response.json();
                return result;
            } else {
                console.error('Failed to summarize answer');
                return null;
            }
        } catch (error) {
            console.error('Error summarizing answer:', error);
            return null;
        }
    }
}

// Global voice manager instance
let voiceManager;

// Initialize voice manager when page loads
document.addEventListener('DOMContentLoaded', () => {
    voiceManager = new VoiceManager();
});

// Global functions for HTML onclick handlers
function toggleVoiceRecording() {
    if (voiceManager) {
        voiceManager.toggleVoiceRecording();
    }
}

function stopVoiceRecording() {
    if (voiceManager) {
        voiceManager.stopVoiceRecording();
    }
}

// Voice mode functions
function startVoiceModeRecording() {
    if (voiceManager) {
        voiceManager.startVoiceModeRecording();
    }
}

function stopVoiceModeRecording() {
    if (voiceManager) {
        voiceManager.stopVoiceModeRecording();
    }
}

function refreshAnalysis() {
    if (voiceManager.currentTranscript.trim()) {
        voiceManager.generateAndUpdateSummary();
    } else {
        showNotification('Please speak first to generate analysis', 'info');
    }
}

function refreshSummary() {
    if (voiceManager.currentTranscript.trim()) {
        voiceManager.generateAndUpdateSummary();
    } else {
        showNotification('Please speak first to generate summary', 'info');
    }
}

async function loadPdfReports() {
    try {
        const response = await fetch('http://localhost:5000/api/get-voice-files');
        const data = await response.json();
        
        if (data.files && data.files.pdfs) {
            displayPdfReports(data.files.pdfs);
        }
    } catch (error) {
        console.error('Error loading PDF reports:', error);
        showNotification('Failed to load PDF reports', 'error');
    }
}

function displayPdfReports(pdfs) {
    const pdfContent = document.getElementById('voice-pdf-content');
    if (!pdfContent) return;
    
    if (pdfs.length === 0) {
        pdfContent.innerHTML = `
            <div class="pdf-placeholder">
                <i class="bi bi-file-pdf"></i>
                <p>No PDF reports available yet</p>
            </div>
        `;
        return;
    }
    
    let pdfHTML = '<div class="pdf-list">';
    
    // Sort by date (newest first)
    pdfs.sort((a, b) => new Date(b.created) - new Date(a.created));
    
    pdfs.slice(0, 5).forEach(pdf => {
        const date = new Date(pdf.created);
        const dateStr = date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
        const fileSize = (pdf.size / 1024).toFixed(1) + ' KB';
        
        pdfHTML += `
            <div class="pdf-item">
                <div class="pdf-item-header">
                    <div class="pdf-filename">${pdf.filename}</div>
                    <div class="pdf-date">${dateStr}</div>
                </div>
                <div class="pdf-info">
                    <small class="text-white-50">Size: ${fileSize}</small>
                </div>
                <div class="pdf-actions">
                    <button class="pdf-btn" onclick="downloadPdf('${pdf.filename}')">
                        <i class="bi bi-download"></i> Download
                    </button>
                    <button class="pdf-btn" onclick="viewPdfInfo('${pdf.filename}')">
                        <i class="bi bi-info-circle"></i> Info
                    </button>
                </div>
            </div>
        `;
    });
    
    pdfHTML += '</div>';
    pdfContent.innerHTML = pdfHTML;
}


function viewPdfInfo(filename) {
    showNotification(`PDF: ${filename}`, 'info');
}

const originalSendMessage = window.sendMessage;

window.sendMessage = async function() {
    const userInput = document.getElementById('user-input');
    const message = userInput.value.trim();
    
    if (message) {
        // Call original send message function
        if (originalSendMessage) {
            originalSendMessage();
        }
        
        // Wait for response and then summarize
        // Summary message display disabled
        // setTimeout(async () => {
        //     const chatBox = document.getElementById('chat-box');
        //     const lastMessage = chatBox.lastElementChild;
        //     
        //     if (lastMessage && lastMessage.classList.contains('bot-message')) {
        //         const answerText = lastMessage.textContent;
        //         const summaryResult = await voiceManager.summarizeAnswer(answerText);
        //
        //         if (summaryResult && summaryResult.summary) {
        //             // Add summary text (not the full object) as a separate message
        //             addSummaryMessage(summaryResult.summary);
        //         }
        //     }
        // }, 2000);
    }
};

function addSummaryMessage(summary) {
    const chatBox = document.getElementById('chat-box');
    const summaryDiv = document.createElement('div');
    summaryDiv.className = 'summary-message mb-3';
    summaryDiv.innerHTML = `
        <div class="d-flex align-items-start">
            <i class="bi bi-file-text me-2 text-warning"></i>
            <div>
                <small class="text-muted">Summary:</small>
                <p class="mb-0">${summary}</p>
            </div>
        </div>
    `;
    chatBox.appendChild(summaryDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
}

// Download Keywords Only Function
async function downloadKeywordsOnly() {
    try {
        const summaryBox = document.getElementById('voice-summary-box');
        const downloadBtn = document.getElementById('btn-download-keywords');
        
        if (!summaryBox || !summaryBox.dataset.analysisData) {
            showNotification('No analysis data available. Please start speaking first.', 'warning');
            return;
        }
        
        const analysis = JSON.parse(summaryBox.dataset.analysisData);
        
        if (!analysis.keywords || analysis.keywords.length === 0) {
            showNotification('No keywords found in the analysis.', 'info');
            return;
        }
        
        // Show loading state
        const originalHTML = downloadBtn.innerHTML;
        downloadBtn.innerHTML = '<i class="bi bi-hourglass-split"></i><span>Preparing...</span>';
        downloadBtn.disabled = true;
        
        // Create keywords document content
        const timestamp = new Date().toLocaleString();
        const keywordsText = analysis.keywords.join(', ');
        
        let txtContent = `KEYWORDS EXTRACT\n`;
        txtContent += `Generated: ${timestamp}\n`;
        txtContent += `================================\n\n`;
        txtContent += `Total Keywords: ${analysis.keywords.length}\n\n`;
        txtContent += `Keywords:\n`;
        txtContent += `${analysis.keywords.map((kw, idx) => `${idx + 1}. ${kw}`).join('\n')}\n\n`;
        
        if (analysis.topics && analysis.topics.length > 0) {
            txtContent += `Topics: ${analysis.topics.join(', ')}\n\n`;
        }
        
        if (analysis.action_items && analysis.action_items.length > 0) {
            txtContent += `Action Items:\n`;
            txtContent += `${analysis.action_items.map((item, idx) => `${idx + 1}. ${item}`).join('\n')}\n\n`;
        }
        
        // Create blob and download
        const blob = new Blob([txtContent], { type: 'text/plain' });
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        
        const timestamp_file = new Date().toISOString().slice(0, 19).replace(/:/g, '-');
        link.download = `keywords_${timestamp_file}.txt`;
        
        document.body.appendChild(link);
        link.click();
        
        // Cleanup
        setTimeout(() => {
            window.URL.revokeObjectURL(url);
            document.body.removeChild(link);
        }, 100);
        
        // Show success state
        downloadBtn.innerHTML = '<i class="bi bi-check-circle"></i><span>Downloaded!</span>';
        showNotification('Keywords downloaded successfully!', 'success');
        
        // Reset button after delay
        setTimeout(() => {
            downloadBtn.innerHTML = originalHTML;
            downloadBtn.disabled = false;
        }, 2000);
        
    } catch (error) {
        console.error('❌ Error downloading keywords:', error);
        
        // Reset button on error
        const downloadBtn = document.getElementById('btn-download-keywords');
        downloadBtn.innerHTML = '<i class="bi bi-tags"></i><span>Download Keywords</span>';
        downloadBtn.disabled = false;
        
        showNotification(`Failed to download keywords: ${error.message}`, 'error');
    }
}

// Download Latest PDF Function
async function downloadLatestPdf() {
    try {
        const downloadBtn = document.getElementById('btn-download-report');
        
        if (!downloadBtn || downloadBtn.disabled) {
            showNotification('No PDF report available to download', 'warning');
            return;
        }
        
        const pdfFilename = downloadBtn.dataset.pdfFilename;
        
        if (!pdfFilename) {
            // If no specific filename, get the latest PDF
            const response = await fetch('http://localhost:5000/api/get-voice-files');
            const data = await response.json();
            
            if (data.files && data.files.pdfs && data.files.pdfs.length > 0) {
                // Get the most recent PDF
                const latestPdf = data.files.pdfs.sort((a, b) => 
                    new Date(b.created) - new Date(a.created)
                )[0];
                
                await downloadPdf(latestPdf.filename);
            } else {
                showNotification('No PDF reports available. Please start speaking first.', 'info');
            }
        } else {
            // Download the specific PDF
            await downloadPdf(pdfFilename);
        }
        
    } catch (error) {
        console.error('Error downloading latest PDF:', error);
        showNotification('Failed to download PDF report', 'error');
    }
}

// Enhanced download function with better feedback
async function downloadPdf(filename) {
    try {
        const downloadBtn = document.getElementById('btn-download-report');
        const originalText = downloadBtn.innerHTML;
        
        console.log('🎯 Starting PDF download for:', filename);
        
        // Show loading state
        downloadBtn.innerHTML = '<i class="bi bi-hourglass-split"></i><span>Downloading...</span>';
        downloadBtn.disabled = true;
        
        const downloadUrl = `http://localhost:5000/api/download-pdf/${filename}`;
        console.log('📡 Download URL:', downloadUrl);
        
        const response = await fetch(downloadUrl);
        console.log('📥 Response status:', response.status);
        console.log('📥 Response headers:', response.headers);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('❌ Download failed response:', errorText);
            throw new Error(`Download failed: ${response.status} - ${errorText}`);
        }
        
        const blob = await response.blob();
        console.log('📄 Blob size:', blob.size, 'type:', blob.type);
        
        if (blob.size === 0) {
            throw new Error('Downloaded file is empty');
        }
        
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        a.style.display = 'none';
        document.body.appendChild(a);
        a.click();
        
        // Cleanup
        setTimeout(() => {
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
        }, 100);
        
        // Show success state
        downloadBtn.innerHTML = '<i class="bi bi-check-circle"></i><span>Downloaded!</span>';
        showNotification('PDF downloaded successfully!', 'success');
        
        // Reset button after delay
        setTimeout(() => {
            downloadBtn.innerHTML = originalText;
            downloadBtn.disabled = false;
        }, 2000);
        
    } catch (error) {
        console.error('❌ Error downloading PDF:', error);
        
        // Reset button on error
        const downloadBtn = document.getElementById('btn-download-report');
        downloadBtn.innerHTML = '<i class="bi bi-file-pdf"></i><span>Save & Download Report</span>';
        downloadBtn.disabled = false;
        
        // Show more specific error message
        let errorMessage = 'Failed to download PDF';
        if (error.message.includes('Failed to fetch')) {
            errorMessage = 'Cannot connect to server. Please ensure backend is running on port 5000.';
        } else if (error.message.includes('404')) {
            errorMessage = 'PDF file not found on server.';
        } else if (error.message.includes('500')) {
            errorMessage = 'Server error occurred. Please try again.';
        } else {
            errorMessage = `Download failed: ${error.message}`;
        }
        
        showNotification(errorMessage, 'error');
    }
}

// Save and Download Function
async function saveAndDownload() {
    try {
        const downloadBtn = document.getElementById('btn-download-report');
        
        // Get transcript from voice manager first (most reliable)
        let transcript = '';
        const voiceManager = window.voiceManager;
        
        if (voiceManager && voiceManager.currentTranscript) {
            transcript = voiceManager.currentTranscript;
        }
        
        // If not available, get from DOM as fallback
        if (!transcript || transcript.trim().length === 0) {
            const transcriptDiv = document.getElementById('voice-transcript');
            if (transcriptDiv) {
                const text = transcriptDiv.textContent || transcriptDiv.innerText;
                // Filter out the placeholder text
                if (text && !text.includes('Your spoken text will appear here')) {
                    transcript = text.trim();
                }
            }
        }
        
        if (!transcript || transcript.trim().length === 0) {
            showNotification('No transcript content to save. Please start speaking first.', 'warning');
            return;
        }
        
        console.log('🎯 Saving transcript:', transcript.substring(0, 100) + '...');
        
        // Show loading state
        const originalText = downloadBtn.innerHTML;
        downloadBtn.innerHTML = '<i class="bi bi-hourglass-split"></i><span>Saving...</span>';
        downloadBtn.disabled = true;
        
        // Save the transcript
        const saveResponse = await fetch('http://localhost:5000/api/save-transcript', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                text: transcript,
                type: 'final',
                timestamp: new Date().toISOString()
            })
        });
        
        console.log('📥 Save response status:', saveResponse.status);
        
        if (!saveResponse.ok) {
            const errorText = await saveResponse.text();
            console.error('❌ Save failed response:', errorText);
            throw new Error(`Failed to save transcript: ${saveResponse.status} - ${errorText}`);
        }
        
        const result = await saveResponse.json();
        console.log('✅ Transcript saved:', result);
        
        if (!result.pdf_filename) {
            throw new Error('No PDF filename returned from server');
        }
        
        // Update button to downloading state
        downloadBtn.innerHTML = '<i class="bi bi-download"></i><span>Downloading...</span>';
        
        // Wait a moment for PDF to be generated, then download
        setTimeout(async () => {
            try {
                console.log('🎯 Starting download for PDF:', result.pdf_filename);
                await downloadPdf(result.pdf_filename);
                
            } catch (downloadError) {
                console.error('❌ Download error:', downloadError);
                downloadBtn.innerHTML = originalText;
                downloadBtn.disabled = false;
                
                // Show specific error message
                let errorMessage = 'PDF saved but download failed';
                if (downloadError.message.includes('Failed to fetch')) {
                    errorMessage = 'PDF saved but cannot connect to download server. Please check backend connection.';
                } else if (downloadError.message.includes('404')) {
                    errorMessage = 'PDF was generated but file not found. Please try again.';
                } else {
                    errorMessage = `PDF saved but download failed: ${downloadError.message}`;
                }
                
                showNotification(errorMessage, 'warning');
            }
        }, 1500); // Give server time to generate PDF
        
    } catch (error) {
        console.error('❌ Error in saveAndDownload:', error);
        
        // Reset button on error
        const downloadBtn = document.getElementById('btn-download-report');
        downloadBtn.innerHTML = '<i class="bi bi-file-pdf"></i><span>Save & Download Report</span>';
        downloadBtn.disabled = false;
        
        // Show specific error message
        let errorMessage = 'Failed to save and download PDF. Please try again.';
        if (error.message.includes('Failed to fetch')) {
            errorMessage = 'Cannot connect to server. Please ensure backend is running on port 5000.';
        } else if (error.message.includes('save transcript')) {
            errorMessage = 'Failed to save transcript to server. Please try again.';
        } else {
            errorMessage = `Error: ${error.message}`;
        }
        
        showNotification(errorMessage, 'error');
    }
}
