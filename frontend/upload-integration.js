// File Upload Integration - Overrides placeholder functions in script.js
(function() {
    'use strict';
    
    const API_BASE = 'http://localhost:5000/api';
    let uploadedDocuments = [];

    // Load documents list from backend
    async function loadDocumentsList() {
        try {
            const res = await fetch(`${API_BASE}/documents`);
            if (!res.ok) return;
            const data = await res.json();
            uploadedDocuments = (data && data.data && data.data.documents) ? data.data.documents : [];
            renderSidebarFiles();
            renderProjectsDocsList();
        } catch (e) {
            console.warn('Could not load documents:', e);
        }
    }

    // Render files in sidebar
    function renderSidebarFiles() {
        const container = document.getElementById('user-uploaded-files');
        if (!container) return;
        
        if (!uploadedDocuments || uploadedDocuments.length === 0) {
            container.innerHTML = '<div class="text-secondary small ms-2">No files uploaded yet.</div>';
            return;
        }
        
        container.innerHTML = uploadedDocuments.map(doc => {
            const name = doc.filename || 'Untitled';
            const chunks = (doc.metadata && doc.metadata.chunk_count) ? doc.metadata.chunk_count : 0;
            return `<li class="nav-item ms-2">
                        <div class="text-white small d-flex justify-content-between align-items-center py-1">
                            <span class="text-truncate" title="${name}">
                                <i class="bi bi-file-earmark-text me-1"></i>${name}
                            </span>
                            <small class="text-secondary">${chunks}</small>
                        </div>
                    </li>`;
        }).join('');
    }

    // Render documents in Projects view
    function renderProjectsDocsList() {
        const container = document.getElementById('projects-docs-list');
        if (!container) return;
        
        if (!uploadedDocuments || uploadedDocuments.length === 0) {
            container.innerHTML = '<div class="list-group-item bg-dark text-white border-secondary">No files uploaded yet.</div>';
            return;
        }
        
        container.innerHTML = uploadedDocuments.map(doc => {
            const name = doc.filename || 'Untitled';
            const chunks = (doc.metadata && doc.metadata.chunk_count) ? doc.metadata.chunk_count : 0;
            const size = doc.file_size ? (doc.file_size / 1024).toFixed(1) + ' KB' : '';
            return `<div class="list-group-item bg-dark text-white border-secondary">
                        <div class="d-flex w-100 justify-content-between">
                            <h6 class="mb-1"><i class="bi bi-file-earmark-text me-2"></i>${name}</h6>
                            <small>${chunks} chunks</small>
                        </div>
                        <small class="text-secondary">Size: ${size} | You can now ask questions about this file from the Ask tab.</small>
                    </div>`;
        }).join('');
    }

    // Upload file to backend
    async function uploadSelectedFile(file) {
        try {
            if (window.showNotification) {
                window.showNotification(`Uploading ${file.name}...`, 'info');
            }
            
            const formData = new FormData();
            formData.append('file', file);
            
            const res = await fetch(`${API_BASE}/upload`, {
                method: 'POST',
                body: formData
            });
            
            if (!res.ok) {
                const errorText = await res.text();
                throw new Error(`Upload failed (${res.status}): ${errorText}`);
            }
            
            const data = await res.json();
            const chunks = (data && data.data && typeof data.data.chunks_processed === 'number') ? data.data.chunks_processed : 0;
            
            if (window.showNotification) {
                window.showNotification(`✅ Uploaded: ${file.name}. Processed ${chunks} chunks. You can now ask questions about it!`, 'success');
            }
            
            // Reload documents list
            await loadDocumentsList();
            return true;
            
        } catch (err) {
            console.error('Upload error:', err);
            if (window.showNotification) {
                window.showNotification(`❌ Upload error: ${err.message}`, 'error');
            }
            return false;
        }
    }

    // Override: Sidebar "Upload New File" button
    window.showRealFileUpload = function() {
        const picker = document.createElement('input');
        picker.type = 'file';
        picker.accept = '.pdf,.txt,.docx,.xlsx,.csv,.pptx,.jpg,.jpeg,.png,.json';
        picker.onchange = async (e) => {
            const file = e.target.files && e.target.files[0];
            if (file) {
                await uploadSelectedFile(file);
            }
        };
        picker.click();
    };

    // Override: Projects view upload button
    window.uploadFile = function() {
        const input = document.getElementById('file-upload');
        if (!input || !input.files || input.files.length === 0) {
            if (window.showNotification) {
                window.showNotification('Please choose a file first.', 'danger');
            }
            return;
        }
        const file = input.files[0];
        uploadSelectedFile(file).then(() => {
            input.value = '';
        });
    };

    // Enhanced Projects view handler
    window.handleProjectsUpload = function() {
        window.uploadFile();
    };

    // Setup drag & drop on chat box
    function setupDragAndDrop() {
        const chatBox = document.getElementById('chat-box');
        if (!chatBox) return;
        
        const prevent = (e) => { 
            e.preventDefault(); 
            e.stopPropagation(); 
        };
        
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(ev => {
            chatBox.addEventListener(ev, prevent, false);
        });
        
        chatBox.addEventListener('dragover', () => {
            chatBox.style.border = '2px dashed #7e95da';
            chatBox.style.backgroundColor = 'rgba(126, 149, 218, 0.1)';
        });
        
        chatBox.addEventListener('dragleave', () => {
            chatBox.style.border = '';
            chatBox.style.backgroundColor = '';
        });
        
        chatBox.addEventListener('drop', async (e) => {
            chatBox.style.border = '';
            chatBox.style.backgroundColor = '';
            
            const dt = e.dataTransfer;
            const file = dt && dt.files && dt.files[0];
            if (file) {
                await uploadSelectedFile(file);
            }
        });
    }

    // Hook into Projects view rendering to add file input listener
    const originalSwitchView = window.switchView;
    window.switchView = function(view) {
        originalSwitchView(view);
        
        if (view === 'projects') {
            // Wait for DOM to update
            setTimeout(() => {
                const fileInput = document.getElementById('file-upload');
                if (fileInput) {
                    fileInput.addEventListener('change', async (e) => {
                        const file = e.target.files && e.target.files[0];
                        if (file) {
                            await uploadSelectedFile(file);
                            e.target.value = ''; // Reset input
                        }
                    });
                }
                renderProjectsDocsList();
            }, 100);
        }
    };

    // Initialize on page load
    document.addEventListener('DOMContentLoaded', () => {
        console.log('📁 File Upload Integration Loaded');
        loadDocumentsList();
        setupDragAndDrop();
    });

})();
