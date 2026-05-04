/**
 * UML Diagram Generator - Frontend JavaScript
 * Handles API calls, UI interactions, and PlantUML diagram rendering.
 */

// API Configuration
const API_BASE = ''; // Empty string means same origin

// State
let currentDiagrams = {};
let currentDiagramType = 'class_diagram';
let extractedData = null;
let isLoading = false;

// DOM Elements
const elements = {
    requirementText: document.getElementById('requirementText'),
    fileInput: document.getElementById('fileInput'),
    fileName: document.getElementById('fileName'),
    generateBtn: document.getElementById('generateBtn'),
    clearBtn: document.getElementById('clearBtn'),
    exampleBtn: document.getElementById('exampleBtn'),
    errorMessage: document.getElementById('errorMessage'),
    loadingSpinner: document.getElementById('loadingSpinner'),
    outputSection: document.getElementById('outputSection'),
    classCount: document.getElementById('classCount'),
    relationshipCount: document.getElementById('relationshipCount'),
    attributeCount: document.getElementById('attributeCount'),
    methodCount: document.getElementById('methodCount'),
    classList: document.getElementById('classList'),
    diagramContent: document.getElementById('diagramContent'),
    downloadBtn: document.getElementById('downloadBtn'),
    downloadAllBtn: document.getElementById('downloadAllBtn'),
    tabButtons: document.querySelectorAll('.tab-btn')
};

// Safe access helper functions
function safeLength(value) {
    return Array.isArray(value) ? value.length : 0;
}

function safeKeys(obj) {
    return obj && typeof obj === 'object' ? Object.keys(obj).length : 0;
}

function safeMap(arr, fn) {
    return Array.isArray(arr) ? arr.map(fn) : [];
}


// Event Listeners
document.addEventListener('DOMContentLoaded', () => {
    initializeEventListeners();
});

function initializeEventListeners() {
    // Generate button
    elements.generateBtn.addEventListener('click', generateDiagrams);
    
    // Clear button
    elements.clearBtn.addEventListener('click', clearAll);
    
    // Example button
    elements.exampleBtn.addEventListener('click', loadExample);
    
    // File input
    elements.fileInput.addEventListener('change', handleFileUpload);
    
    // Tab buttons
    elements.tabButtons.forEach(btn => {
        btn.addEventListener('click', () => switchDiagram(btn.dataset.diagram));
    });
    
    // Download buttons
    elements.downloadBtn.addEventListener('click', downloadCurrentDiagram);
    elements.downloadAllBtn.addEventListener('click', downloadAllDiagrams);
}

// Generate UML Diagrams
async function generateDiagrams() {
    const text = elements.requirementText.value.trim();
    
    if (!text) {
        showError('Please enter requirements text or upload a file.');
        return;
    }
    
    showLoading(true);
    hideError();
    
    try {
        const response = await fetch(`${API_BASE}/api/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ text })
        });
        
        if (!response.ok) {
            throw new Error('Failed to generate diagrams');
        }
        
        const data = await response.json();
        console.log('API Response received:', data);
        
        // Validate response structure
        if (!data || !data.success || typeof data.diagrams !== 'object') {
            throw new Error(data.error || 'Invalid API response structure');
        }
        
        // Store data
        currentDiagrams = data.diagrams || {};
        extractedData = data;
        
        console.log('Diagram types generated:', Object.keys(currentDiagrams));
        
        // Update UI
        updateExtractedInfo(extractedData);
        showOutputSection();
        
        // Show warnings if any
        if (data.warnings && data.warnings.length > 0) {
            console.warn('Extraction warnings:', data.warnings);
        }
        
        // Display first diagram
        switchDiagram('class_diagram');
        
    } catch (error) {
        showError(error.message);
    } finally {
        showLoading(false);
    }
}

// Update Extracted Information Display
function updateExtractedInfo(data) {
    console.log('updateExtractedInfo data:', data);
    
    const classes = data?.classes || [];
    const relationships = data?.relationships || [];
    
    // Count attributes and methods across all classes
    let totalAttrs = 0;
    let totalMethods = 0;
    classes.forEach(cls => {
        totalAttrs += safeLength(cls.attributes);
        totalMethods += safeLength(cls.methods);
    });
    
    elements.classCount.textContent = classes.length;
    elements.relationshipCount.textContent = relationships.length;
    elements.attributeCount.textContent = totalAttrs;
    elements.methodCount.textContent = totalMethods;
    
    // Display class tags with confidence
    elements.classList.innerHTML = classes.map(cls => {
        const name = typeof cls === 'string' ? cls : cls.name;
        const confidence = typeof cls === 'object' ? cls.confidence : 1.0;
        const opacity = Math.max(0.5, confidence);
        return `<span class="class-tag" style="opacity: ${opacity}" title="Confidence: ${(confidence * 100).toFixed(0)}%">${name}</span>`;
    }).join('');
    
    // Show confidence badge
    if (data.confidence !== undefined) {
        const confPercent = (data.confidence * 100).toFixed(0);
        const confColor = data.confidence > 0.7 ? '#27ae60' : data.confidence > 0.4 ? '#f39c12' : '#e74c3c';
        const confBadge = document.getElementById('confidenceBadge');
        if (confBadge) {
            confBadge.textContent = `Confidence: ${confPercent}%`;
            confBadge.style.color = confColor;
        }
    }
}


// Switch Between Diagram Types
function switchDiagram(diagramType) {
    if (isLoading) return;
    
    console.log('switchDiagram to:', diagramType);
    
    currentDiagramType = diagramType;
    
    // Update tab buttons
    elements.tabButtons.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.diagram === diagramType);
    });
    
    // Display diagram — now using PlantUML server rendering
    const diagramData = currentDiagrams?.[diagramType];
    if (diagramData) {
        renderPlantUMLDiagram(diagramData);
    } else {
        elements.diagramContent.innerHTML = '<p class="placeholder">Diagram not available</p>';
    }
}

// Render PlantUML diagram using server URL
function renderPlantUMLDiagram(diagramData) {
    const container = elements.diagramContent;
    
    if (!diagramData) {
        container.innerHTML = '<p class="placeholder">No diagram data</p>';
        return;
    }
    
    // diagramData has: { plantuml, svg_url, png_url }
    const svgUrl = diagramData.svg_url;
    const plantumlText = diagramData.plantuml;
    
    // Create diagram view with image
    container.innerHTML = `
        <div class="diagram-view">
            <div class="diagram-image-container" id="diagramImageContainer">
                <img src="${svgUrl}" 
                     alt="UML Diagram" 
                     class="plantuml-image"
                     onerror="handleImageError(this)"
                     loading="lazy" />
            </div>
        </div>
    `;
}

// Toggle between diagram image and source code
function showDiagramImage(btn) {
    document.getElementById('diagramImageContainer').classList.remove('hidden');
    document.getElementById('diagramSourceContainer').classList.add('hidden');
    btn.parentElement.querySelectorAll('.toolbar-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
}

function showDiagramSource(btn) {
    document.getElementById('diagramImageContainer').classList.add('hidden');
    document.getElementById('diagramSourceContainer').classList.remove('hidden');
    btn.parentElement.querySelectorAll('.toolbar-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
}

// Handle image load error (PlantUML server unreachable)
function handleImageError(img) {
    const container = img.parentElement;
    container.innerHTML = `
        <div class="image-error">
            <p>⚠️ Could not render diagram from PlantUML server.</p>
            <p>Switch to <strong>Source</strong> view to see the PlantUML code.</p>
            <p style="font-size: 12px; color: #999;">Requires internet access to render via plantuml.com</p>
        </div>
    `;
}

// Copy PlantUML source to clipboard
function copyPlantUML() {
    const diagramData = currentDiagrams?.[currentDiagramType];
    if (diagramData?.plantuml) {
        navigator.clipboard.writeText(diagramData.plantuml).then(() => {
            const btn = document.querySelector('.copy-btn');
            if (btn) {
                btn.textContent = '✅ Copied!';
                setTimeout(() => { btn.textContent = '📋 Copy'; }, 2000);
            }
        });
    }
}

// Escape HTML for displaying source code
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Download Current Diagram as PlantUML text
function downloadCurrentDiagram() {
    if (isLoading) return;
    
    const diagramData = currentDiagrams?.[currentDiagramType];
    if (!diagramData?.plantuml) {
        console.warn('No PlantUML data for current diagram:', currentDiagramType);
        return;
    }
    
    console.log('Downloading diagram:', currentDiagramType);
    
    const blob = new Blob([diagramData.plantuml], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    
    const a = document.createElement('a');
    a.href = url;
    a.download = `${currentDiagramType}.puml`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

// Download All Diagrams
async function downloadAllDiagrams() {
    if (safeKeys(currentDiagrams) === 0) {
        showError('No diagrams to download. Please generate diagrams first.');
        return;
    }
    
    for (const [name, diagramData] of Object.entries(currentDiagrams || {})) {
        if (diagramData?.plantuml) {
            const blob = new Blob([diagramData.plantuml], { type: 'text/plain' });
            const url = URL.createObjectURL(blob);
            
            const a = document.createElement('a');
            a.href = url;
            a.download = `${name}.puml`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }
        
        // Small delay between downloads
        await new Promise(resolve => setTimeout(resolve, 200));
    }
}

// Load Example
async function loadExample() {
    try {
        const response = await fetch(`${API_BASE}/api/example`);
        const data = await response.json();
        elements.requirementText.value = data.example;
    } catch (error) {
        // Fallback example
        elements.requirementText.value = `
The University System manages students and courses. A student has a name, email, and student ID.
Students can enroll in courses and view grades. A course has a title, code, and credit hours.
Professors teach courses. Each professor has a name and department.
The registrar manages enrollment. Enrollment depends on available seats.
        `.trim();
    }
}

// Handle File Upload
function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) {
        elements.fileName.textContent = 'No file chosen';
        return;
    }
    
    elements.fileName.textContent = file.name;
    
    const reader = new FileReader();
    reader.onload = function(e) {
        const content = e.target.result;
        elements.requirementText.value = content;
    };
    reader.readAsText(file);
}

// Clear All
function clearAll() {
    elements.requirementText.value = '';
    elements.fileInput.value = '';
    elements.fileName.textContent = 'No file chosen';
    hideError();
    showLoading(false);
    elements.outputSection.classList.add('hidden');
    currentDiagrams = {};
    extractedData = null;
    currentDiagramType = 'class_diagram';
}

// Show/Hide Loading
function showLoading(show) {
    isLoading = show;
    elements.loadingSpinner.classList.toggle('hidden', !show);
    elements.generateBtn.disabled = show;
    
    // Disable tabs and downloads during loading
    elements.tabButtons.forEach(btn => btn.disabled = show);
    elements.downloadBtn.disabled = show;
    elements.downloadAllBtn.disabled = show;
}

// Show/Hide Output Section
function showOutputSection() {
    elements.outputSection.classList.remove('hidden');
}

// Show Error
function showError(message) {
    elements.errorMessage.textContent = message;
    elements.errorMessage.classList.remove('hidden');
}

// Hide Error
function hideError() {
    elements.errorMessage.classList.add('hidden');
}
