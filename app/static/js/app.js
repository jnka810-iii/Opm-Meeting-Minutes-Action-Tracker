/**
 * OpmMeet-AI — Main JavaScript
 * Presentation behaviour only; visual state lives in modern.css.
 */

(function () {
  'use strict';

  document.addEventListener('DOMContentLoaded', function () {
    initUploadZone();
    initTranscriptForm();
    initDeleteButtons();
    initToasts();
  });

  // ========================================
  // File Upload Zone (Drag & Drop)
  // ========================================
  function initUploadZone() {
    const uploadZone = document.querySelector('.upload-zone');
    const fileInput = document.getElementById('transcript_file');

    if (!uploadZone || !fileInput) return;

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
      uploadZone.addEventListener(eventName, preventDefaults, false);
      document.body.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
      e.preventDefault();
      e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
      uploadZone.addEventListener(eventName, () => {
        uploadZone.classList.add('dragover');
      }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
      uploadZone.addEventListener(eventName, () => {
        uploadZone.classList.remove('dragover');
      }, false);
    });

    uploadZone.addEventListener('drop', function (e) {
      const files = e.dataTransfer.files;
      if (files.length > 0) {
        fileInput.files = files;
        showFileName(files[0].name);
        fillTitleFromFile(files[0]);
        clearFieldError('transcript_error');
      }
    }, false);

    uploadZone.addEventListener('click', function () {
      fileInput.click();
    });

    // The drop zone is a div, so give it keyboard parity with a button
    uploadZone.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        fileInput.click();
      }
    });

    fileInput.addEventListener('change', function () {
      if (this.files.length > 0) {
        showFileName(this.files[0].name);
        fillTitleFromFile(this.files[0]);
        clearFieldError('transcript_error');
      }
    });

    // shortcut: reads only .txt/.md in the browser; .docx would need a parser library
    function fillTitleFromFile(file) {
      if (!/\.(txt|md)$/i.test(file.name)) return;
      file.text().then(function (text) {
        const m = text.match(/^##\s*ชื่อการประชุม\s*[\r\n]+\s*([^\r\n]+)/m);
        const titleInput = document.getElementById('meeting_title');
        if (!m || !titleInput) return;
        titleInput.value = m[1].trim();
        titleInput.dispatchEvent(new Event('input')); // clears the "required" error
      });
    }

    function showFileName(name) {
      const display = document.getElementById('file-name-display');
      if (!display) return;
      display.innerHTML =
        '<span class="file-chip"><i class="bi bi-file-earmark-check" aria-hidden="true"></i>' +
        escapeHtml(name) +
        '</span>';
    }
  }

  // ========================================
  // Transcript Form Validation
  // ========================================
  function initTranscriptForm() {
    const form = document.getElementById('transcriptForm');
    if (!form) return;

    const titleInput = document.getElementById('meeting_title');
    const textArea = document.getElementById('transcript_text');
    const fileInput = document.getElementById('transcript_file');
    const submitBtn = document.getElementById('processBtn');

    // Clear an error as soon as the user starts fixing it
    if (titleInput) {
      titleInput.addEventListener('input', function () {
        if (titleInput.value.trim()) {
          titleInput.classList.remove('is-invalid');
          clearFieldError('meeting_title_error');
        }
      });
    }
    if (textArea) {
      textArea.addEventListener('input', function () {
        if (textArea.value.trim()) clearFieldError('transcript_error');
      });
    }

    form.addEventListener('submit', function (e) {
      const hasTitle = titleInput && titleInput.value.trim().length > 0;
      const hasText = textArea && textArea.value.trim().length > 0;
      const hasFile = fileInput && fileInput.files.length > 0;

      let firstInvalid = null;

      if (!hasTitle) {
        if (titleInput) titleInput.classList.add('is-invalid');
        showFieldError('meeting_title_error');
        firstInvalid = titleInput;
      } else {
        clearFieldError('meeting_title_error');
      }

      if (!hasText && !hasFile) {
        showFieldError('transcript_error');
        if (!firstInvalid) firstInvalid = textArea;
      } else {
        clearFieldError('transcript_error');
      }

      if (firstInvalid) {
        e.preventDefault();
        firstInvalid.focus();
        firstInvalid.scrollIntoView({ block: 'center', behavior: 'smooth' });
        return;
      }

      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.innerHTML =
          '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>กำลังสรุป...';
      }
    });
  }

  function showFieldError(id) {
    const el = document.getElementById(id);
    if (el) el.classList.add('is-shown');
  }

  function clearFieldError(id) {
    const el = document.getElementById(id);
    if (el) el.classList.remove('is-shown');
  }

  // ========================================
  // Toast / Flash Notifications
  // ========================================
  function initToasts() {
    document.querySelectorAll('.alert[role="alert"]').forEach(alert => {
      setTimeout(() => {
        const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
        if (bsAlert) bsAlert.close();
      }, 6000);
    });
  }

  // ========================================
  // Chat Interface (Global Functions)
  // ========================================
  window.handleEnter = function (e) {
    if (e.key === 'Enter') {
      window.sendMessage();
    }
  };

  window.sendMessage = async function () {
    const input = document.getElementById('chatInput');
    const chatBox = document.getElementById('chatBox');

    if (!input || !chatBox) return;

    const question = input.value.trim();
    if (!question) return;

    const meetingIdEl = document.querySelector('[data-meeting-id]');
    const meetingId = meetingIdEl
      ? meetingIdEl.dataset.meetingId
      : window.meetingId;

    appendMessage(chatBox, question, 'user');
    input.value = '';

    const loadingEl = document.createElement('div');
    loadingEl.className = 'chat-row';
    loadingEl.innerHTML =
      '<div class="chat-message chat-bot">' +
      '<span class="spinner-border spinner-border-sm text-aubergine" role="status">' +
      '<span class="visually-hidden">กำลังคิด...</span></span></div>';
    chatBox.appendChild(loadingEl);
    chatBox.scrollTop = chatBox.scrollHeight;

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ meeting_id: meetingId, question: question })
      });

      const data = await response.json();
      loadingEl.remove();
      appendMessage(
        chatBox,
        data.answer || 'ขออภัย ยังตอบคำถามนี้ไม่ได้',
        'bot'
      );
    } catch (error) {
      console.error('Chat error:', error);
      loadingEl.remove();
      appendMessage(chatBox, 'เกิดข้อผิดพลาด กรุณาลองใหม่อีกครั้ง', 'bot');
    }
  };

  function appendMessage(container, text, type) {
    const row = document.createElement('div');
    row.className = 'chat-row' + (type === 'user' ? ' chat-row-user' : '');

    const msg = document.createElement('div');
    msg.className = 'chat-message chat-' + type;
    msg.textContent = text;

    row.appendChild(msg);
    container.appendChild(row);
    container.scrollTop = container.scrollHeight;
  }

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  // ========================================
  // Delete Confirmation Modal
  // ========================================
  function initDeleteButtons() {
    document.querySelectorAll('.js-delete-meeting').forEach(btn => {
      btn.addEventListener('click', function () {
        openDeleteModal(this.dataset.meetingId, this.dataset.meetingTitle);
      });
    });
  }

  function openDeleteModal(meetingId, meetingTitle) {
    const titleEl = document.getElementById('meetingTitle');
    const formEl = document.getElementById('deleteForm');
    const modalEl = document.getElementById('deleteModal');

    if (!modalEl) return;

    if (titleEl) titleEl.textContent = meetingTitle || '';
    if (formEl) formEl.action = '/delete_meeting/' + encodeURIComponent(meetingId);

    new bootstrap.Modal(modalEl).show();
  }

  // Kept for templates that call it inline
  window.confirmDelete = openDeleteModal;
})();
