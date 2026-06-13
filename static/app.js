'use strict';

// ── DOM refs ──────────────────────────────────────────────────────────────────
const dropzone           = document.getElementById('dropzone');
const fileInput          = document.getElementById('fileInput');
const dropzonePlaceholder = document.getElementById('dropzonePlaceholder');
const previewImg         = document.getElementById('previewImg');
const analyzeBtn         = document.getElementById('analyzeBtn');
const resetBtn           = document.getElementById('resetBtn');
const uploadError        = document.getElementById('uploadError');

const resultsPanel       = document.getElementById('resultsPanel');
const verdict            = document.getElementById('verdict');
const confidenceLabel    = document.getElementById('confidenceLabel');
const confidenceFill     = document.getElementById('confidenceFill');
const rawScore           = document.getElementById('rawScore');
const origImg            = document.getElementById('origImg');
const camImg             = document.getElementById('camImg');

const spinnerOverlay     = document.getElementById('spinnerOverlay');

// ── State ─────────────────────────────────────────────────────────────────────
let selectedFile = null;

const MAX_FILE_SIZE = 16 * 1024 * 1024; // 16 MB

// ── Drag-and-drop ─────────────────────────────────────────────────────────────
// Prevent the browser from opening the file on accidental drops outside dropzone
['dragenter', 'dragover', 'dragleave', 'drop'].forEach(evt => {
  document.addEventListener(evt, e => e.preventDefault());
});

dropzone.addEventListener('dragover',  () => dropzone.classList.add('drag-active'));
dropzone.addEventListener('dragleave', () => dropzone.classList.remove('drag-active'));
dropzone.addEventListener('drop', e => {
  dropzone.classList.remove('drag-active');
  const file = e.dataTransfer.files[0];
  if (file) handleFile(file);
});

// Keyboard accessibility: Enter/Space triggers file picker
dropzone.addEventListener('keydown', e => {
  if (e.key === 'Enter' || e.key === ' ') {
    e.preventDefault();
    fileInput.click();
  }
});

// ── File input change ─────────────────────────────────────────────────────────
fileInput.addEventListener('change', () => {
  if (fileInput.files[0]) handleFile(fileInput.files[0]);
});

// ── Handle file selection ─────────────────────────────────────────────────────
function handleFile(file) {
  clearError();

  // Client-side validation
  if (!file.type.startsWith('image/')) {
    showError('Please select an image file (PNG, JPG, BMP, TIFF).');
    return;
  }
  if (file.size > MAX_FILE_SIZE) {
    showError(`File is too large (${(file.size / 1024 / 1024).toFixed(1)} MB). Maximum allowed size is 16 MB.`);
    return;
  }

  selectedFile = file;

  // Render preview via FileReader (no network request)
  const reader = new FileReader();
  reader.onload = e => {
    previewImg.src = e.target.result;
    previewImg.classList.remove('hidden');
    dropzonePlaceholder.classList.add('hidden');
  };
  reader.readAsDataURL(file);

  analyzeBtn.disabled = false;
  resultsPanel.classList.add('hidden');
  resetBtn.classList.remove('hidden');
}

// ── Analyze button ────────────────────────────────────────────────────────────
analyzeBtn.addEventListener('click', async () => {
  if (!selectedFile) return;
  await analyzeImage(selectedFile);
});

// ── Core fetch ────────────────────────────────────────────────────────────────
async function analyzeImage(file) {
  const formData = new FormData();
  formData.append('file', file);

  setSpinner(true);
  setAnalyzeBtnState(true);
  resultsPanel.classList.add('hidden');
  clearError();

  try {
    const response = await fetch('/predict', {
      method: 'POST',
      body: formData
      // Do NOT set Content-Type — browser sets it automatically with boundary
    });

    const data = await response.json();

    if (!response.ok || data.status === 'error') {
      throw new Error(data.error || `Server returned ${response.status}`);
    }

    renderResults(data);

  } catch (err) {
    showError(`Analysis failed: ${err.message}`);
  } finally {
    setSpinner(false);
    setAnalyzeBtnState(false);
  }
}

// ── Render results ────────────────────────────────────────────────────────────
function renderResults(data) {
  const isAbnormal = data.prediction !== 'Normal';

  // Verdict badge
  verdict.textContent = data.prediction;
  verdict.className = 'verdict ' + (isAbnormal ? 'verdict--abnormal' : 'verdict--normal');

  // Confidence bar
  const pct = Math.round(data.confidence * 100);
  confidenceLabel.textContent = pct + '%';
  // Set to 0 first so the transition animates from left
  confidenceFill.style.width = '0%';
  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      confidenceFill.style.width = pct + '%';
    });
  });

  // Raw score
  rawScore.textContent = data.raw_score.toFixed(4);

  // Images
  origImg.src = data.orig_image;
  camImg.src  = data.cam_image;

  // Show panel and scroll to it
  resultsPanel.classList.remove('hidden');
  setTimeout(() => {
    resultsPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }, 100);
}

// ── Reset ─────────────────────────────────────────────────────────────────────
resetBtn.addEventListener('click', resetAll);

function resetAll() {
  selectedFile = null;
  fileInput.value = '';

  previewImg.src = '';
  previewImg.classList.add('hidden');
  dropzonePlaceholder.classList.remove('hidden');

  analyzeBtn.disabled = true;
  resetBtn.classList.add('hidden');

  resultsPanel.classList.add('hidden');
  clearError();

  // Reset confidence bar
  confidenceFill.style.width = '0%';
}

// ── UI helpers ────────────────────────────────────────────────────────────────
function setSpinner(visible) {
  spinnerOverlay.classList.toggle('hidden', !visible);
}

function setAnalyzeBtnState(loading) {
  analyzeBtn.disabled = loading;
  analyzeBtn.textContent = loading ? 'Analyzing…' : '';

  if (!loading) {
    // Restore icon + text
    analyzeBtn.innerHTML = `
      <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
        <circle cx="9" cy="9" r="8" stroke="currentColor" stroke-width="1.5"/>
        <path d="M6 9l2 2 4-4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
      Analyze Scan`;
  }
}

function showError(msg) {
  uploadError.textContent = msg;
  uploadError.classList.remove('hidden');
}

function clearError() {
  uploadError.textContent = '';
  uploadError.classList.add('hidden');
}
