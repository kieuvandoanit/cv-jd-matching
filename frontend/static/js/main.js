// Main JavaScript for CV-JD Matcher

const API_BASE_URL = window.location.origin;

// DOM Elements
const uploadForm = document.getElementById('uploadForm');
const cvFile = document.getElementById('cvFile');
const jdFile = document.getElementById('jdFile');
const cvDropZone = document.getElementById('cvDropZone');
const jdDropZone = document.getElementById('jdDropZone');
const matchButton = document.getElementById('matchButton');
const buttonText = document.getElementById('buttonText');
const buttonLoader = document.getElementById('buttonLoader');
const progressBar = document.getElementById('progressBar');
const progressBarFill = document.getElementById('progressBarFill');
const progressText = document.getElementById('progressText');
const errorMessage = document.getElementById('errorMessage');
const errorText = document.getElementById('errorText');
const cvFileName = document.getElementById('cvFileName');
const jdFileName = document.getElementById('jdFileName');
const cvFileNameText = document.getElementById('cvFileNameText');
const jdFileNameText = document.getElementById('jdFileNameText');

// Setup drag and drop
setupDropZone(cvDropZone, cvFile, cvFileNameText, cvFileName);
setupDropZone(jdDropZone, jdFile, jdFileNameText, jdFileName);

// Setup file input change listeners
cvFile.addEventListener('change', () => handleFileSelect(cvFile, cvFileNameText, cvFileName));
jdFile.addEventListener('change', () => handleFileSelect(jdFile, jdFileNameText, jdFileName));

// Form submission
uploadForm.addEventListener('submit', handleSubmit);

function setupDropZone(dropZone, fileInput, nameText, nameContainer) {
    // Click to upload
    dropZone.addEventListener('click', () => fileInput.click());

    // Drag and drop events
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.add('border-indigo-500', 'bg-indigo-50');
        });
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.remove('border-indigo-500', 'bg-indigo-50');
        });
    });

    dropZone.addEventListener('drop', (e) => {
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            handleFileSelect(fileInput, nameText, nameContainer);
        }
    });
}

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

function handleFileSelect(input, nameText, nameContainer) {
    if (input.files.length > 0) {
        const file = input.files[0];
        nameText.textContent = file.name;
        nameContainer.classList.remove('hidden');
    }
}

async function handleSubmit(e) {
    e.preventDefault();

    // Validate files
    if (!cvFile.files.length || !jdFile.files.length) {
        showError('Please select both CV and JD files');
        return;
    }

    // Hide error
    hideError();

    // Disable button
    setLoading(true);

    try {
        // Show progress
        updateProgress(10, 'Uploading files...');

        // Create form data
        const formData = new FormData();
        formData.append('cv_file', cvFile.files[0]);
        formData.append('jd_file', jdFile.files[0]);

        // Upload and match
        updateProgress(30, 'Processing CV...');

        const response = await fetch(`${API_BASE_URL}/api/match`, {
            method: 'POST',
            body: formData
        });

        updateProgress(70, 'Matching skills...');

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Matching failed');
        }

        const result = await response.json();

        updateProgress(100, 'Complete!');

        // Store result and redirect
        sessionStorage.setItem('matchResult', JSON.stringify(result));

        setTimeout(() => {
            window.location.href = '/results';
        }, 500);

    } catch (error) {
        console.error('Error:', error);
        showError(error.message || 'An error occurred during matching');
        setLoading(false);
        hideProgress();
    }
}

function setLoading(loading) {
    matchButton.disabled = loading;

    if (loading) {
        buttonText.classList.add('hidden');
        buttonLoader.classList.remove('hidden');
        progressBar.classList.remove('hidden');
    } else {
        buttonText.classList.remove('hidden');
        buttonLoader.classList.add('hidden');
    }
}

function updateProgress(percent, text) {
    progressBarFill.style.width = `${percent}%`;
    progressText.textContent = text;
    progressBar.classList.remove('hidden');
}

function hideProgress() {
    progressBar.classList.add('hidden');
}

function showError(message) {
    errorText.textContent = message;
    errorMessage.classList.remove('hidden');
}

function hideError() {
    errorMessage.classList.add('hidden');
}

// Export result function
function exportResults(data, filename = 'cv_jd_match_result.json') {
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

// Make available globally
window.exportResults = exportResults;

