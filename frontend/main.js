const API_BASE = 'http://localhost:5000';

function switchTab(tabId, event) {
    if(event) event.preventDefault();
    document.querySelectorAll('.tab-content').forEach(el => el.style.display = 'none');
    document.getElementById(tabId).style.display = 'block';
    
    document.querySelectorAll('nav a').forEach(el => el.classList.remove('active'));
    if(event) {
        event.target.classList.add('active');
    }
}

async function predictIdea() {
    const text = document.getElementById('ideaText').value;
    const domain = document.getElementById('ideaDomain').value;
    
    if (!text.trim()) {
        alert("Please enter an idea to predict!");
        return;
    }

    document.getElementById('ideaResult').style.display = 'none';
    if (document.getElementById('suggestionsArea')) {
        document.getElementById('suggestionsArea').style.display = 'none';
        document.getElementById('btnSuggest').style.display = 'inline-block';
    }
    document.getElementById('ideaLoader').style.display = 'block';

    try {
        const response = await fetch(`${API_BASE}/predict-idea`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ idea: text, domain: domain })
        });
        const data = await response.json();
        
        if (data.error) throw new Error(data.error);

        document.getElementById('ideaResult').style.display = 'block';
        animateScore(document.getElementById('ideaScore'), Math.round(data.score));
    } catch (err) {
        alert("Error predicting idea: " + err.message);
    } finally {
        document.getElementById('ideaLoader').style.display = 'none';
    }
}

async function suggestImprovements() {
    const text = document.getElementById('ideaText').value;
    const domain = document.getElementById('ideaDomain').value;
    const score = document.getElementById('ideaScore').innerText;

    let targetApiKey = localStorage.getItem('gemini_api_key') || null;

    document.getElementById('suggestionsArea').style.display = 'none';
    document.getElementById('suggestLoader').style.display = 'block';
    document.getElementById('btnSuggest').style.display = 'none';

    try {
        const response = await fetch(`${API_BASE}/suggest-improvements`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ idea: text, domain: domain, score: score, api_key: targetApiKey })
        });
        const data = await response.json();
        
        if (data.error) throw new Error(data.error);

        // Render response handling markdown roughly
        document.getElementById('suggestionText').innerHTML = data.suggestions.replace(/\*\*(.*?)\*\*/g, '<b>$1</b>').replace(/\n/g, '<br>');
        document.getElementById('suggestionsArea').style.display = 'block';
        document.getElementById('btnSuggest').style.display = 'inline-block';
    } catch (err) {
        alert("Error getting suggestions: " + err.message);
        document.getElementById('btnSuggest').style.display = 'inline-block';
    } finally {
        document.getElementById('suggestLoader').style.display = 'none';
    }
}

let selectedFiles = [];

function handleFolderSelect(event) {
    selectedFiles = event.target.files;
    const msg = document.getElementById('folderSelectedMsg');
    const btn = document.getElementById('folderAnalyzeBtn');
    
    if (selectedFiles.length > 0) {
        // filter out huge build folders like node_modules to avoid freeze
        const filteredFiles = [];
        let skipped = 0;
        for (let i = 0; i < selectedFiles.length; i++) {
            const path = selectedFiles[i].webkitRelativePath || '';
            if (path.includes('node_modules') || path.includes('.git/') || path.includes('venv/') || path.includes('__pycache__')) {
                skipped++;
                continue;
            }
            filteredFiles.push(selectedFiles[i]);
        }
        
        selectedFiles = filteredFiles;
        
        msg.innerText = `${selectedFiles.length} source files detected (ignored ${skipped} cached/module files) ready for analysis.`;
        msg.style.display = 'block';
        btn.disabled = false;
        btn.style.opacity = '1';
        btn.style.cursor = 'pointer';
        document.getElementById('folderResult').style.display = 'none';
    } else {
        msg.innerText = "No files selected or folder empty.";
        msg.style.display = 'block';
        btn.disabled = true;
        btn.style.opacity = '0.5';
    }
}

async function predictFolder() {
    if (selectedFiles.length === 0) return;

    document.getElementById('folderResult').style.display = 'none';
    if (document.getElementById('folderSuggestionsArea')) {
        document.getElementById('folderSuggestionsArea').style.display = 'none';
        document.getElementById('btnFolderSuggest').style.display = 'inline-block';
    }
    document.getElementById('folderLoader').style.display = 'block';

    const formData = new FormData();
    // Only upload file structure up to a max limit
    const maxFiles = Math.min(selectedFiles.length, 1000); 
    let filesAppended = 0;
    for (let i = 0; i < maxFiles; i++) {
        const file = selectedFiles[i];
        // Append file with explicit filename to ensure Flask doesn't reject it as empty
        formData.append('files', file, file.webkitRelativePath || file.name || `file_${i}`);
        filesAppended++;
    }
    
    if (filesAppended === 0) {
        alert("No valid files to upload after filtering.");
        document.getElementById('folderLoader').style.display = 'none';
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/predict-folder`, {
            method: 'POST',
            body: formData
        });
        const data = await response.json();
        
        if (data.error) throw new Error(data.error);

        document.getElementById('folderResult').style.display = 'block';
        animateScore(document.getElementById('folderScore'), Math.round(data.score));
        document.getElementById('metricFiles').innerText = data.metrics.num_files;
        document.getElementById('metricLoc').innerText = data.metrics.total_loc;
        
        const techsDiv = document.getElementById('metricTechs');
        techsDiv.innerHTML = '';
        if (data.metrics.technologies_detected && data.metrics.technologies_detected.length > 0) {
            data.metrics.technologies_detected.forEach(tech => {
                const span = document.createElement('span');
                span.className = 'tech-tag';
                span.innerText = tech;
                techsDiv.appendChild(span);
            });
        } else {
            techsDiv.innerText = 'None';
        }
        
        document.getElementById('folderResult').style.display = 'block';
    } catch (err) {
        alert("Error predicting folder: " + err.message + "\nMake sure the backend is running and model trained.");
    } finally {
        document.getElementById('folderLoader').style.display = 'none';
    }
}

async function suggestFolderImprovements() {
    const score = document.getElementById('folderScore').innerText;
    const numFiles = document.getElementById('metricFiles').innerText;
    const totalLoc = document.getElementById('metricLoc').innerText;
    
    const techSpans = document.querySelectorAll('#metricTechs .tech-tag');
    let techs = [];
    techSpans.forEach(span => techs.push(span.innerText));
    
    let targetApiKey = localStorage.getItem('gemini_api_key') || null;

    document.getElementById('folderSuggestionsArea').style.display = 'none';
    document.getElementById('folderSuggestLoader').style.display = 'block';
    document.getElementById('btnFolderSuggest').style.display = 'none';

    try {
        const response = await fetch(`${API_BASE}/suggest-folder`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ 
                score: score, 
                num_files: numFiles, 
                total_loc: totalLoc, 
                technologies: techs,
                api_key: targetApiKey 
            })
        });
        const data = await response.json();
        
        if (data.error) throw new Error(data.error);

        document.getElementById('folderSuggestionText').innerHTML = data.suggestions.replace(/\*\*(.*?)\*\*/g, '<b>$1</b>').replace(/\n/g, '<br>');
        document.getElementById('folderSuggestionsArea').style.display = 'block';
        document.getElementById('btnFolderSuggest').style.display = 'inline-block';
    } catch (err) {
        alert("Error getting folder suggestions: " + err.message);
        document.getElementById('btnFolderSuggest').style.display = 'inline-block';
    } finally {
        document.getElementById('folderSuggestLoader').style.display = 'none';
    }
}

// --- Drag and Drop Support ---
const dropZone = document.querySelector('.file-upload-area');

dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.style.borderColor = 'var(--accent-1)';
    dropZone.style.background = 'rgba(59, 130, 246, 0.1)';
});

dropZone.addEventListener('dragleave', (e) => {
    e.preventDefault();
    dropZone.style.borderColor = 'var(--glass-border)';
    dropZone.style.background = 'rgba(0, 0, 0, 0.2)';
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.style.borderColor = 'var(--glass-border)';
    dropZone.style.background = 'rgba(0, 0, 0, 0.2)';
    
    if (e.dataTransfer && e.dataTransfer.files) {
        const input = document.getElementById('folderInput');
        input.files = e.dataTransfer.files;
        handleFolderSelect({ target: input });
    }
});

function animateScore(targetElement, targetScore) {
    let start = 0;
    const duration = 2000;
    const startTime = performance.now();
    
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const easeOut = 1 - Math.pow(1 - progress, 4);
        
        targetElement.innerText = Math.round(start + (targetScore - start) * easeOut);
        
        if (progress < 1) {
            requestAnimationFrame(update);
        } else {
            targetElement.innerText = targetScore;
            triggerConfetti();
        }
    }
    requestAnimationFrame(update);
}

function triggerConfetti() {
    const colors = ['#00f0ff', '#ff2a5f', '#7000ff', '#ffffff'];
    for(let i=0; i<40; i++) {
        const particle = document.createElement('div');
        particle.className = 'particle';
        particle.style.background = colors[Math.floor(Math.random() * colors.length)];
        
        const size = Math.random() * 12 + 6;
        particle.style.width = size + 'px';
        particle.style.height = size + 'px';
        
        const rect = document.querySelector('.active').getBoundingClientRect();
        const x = window.innerWidth / 2;
        const y = window.innerHeight / 2;
        particle.style.left = x + 'px';
        particle.style.top = y + 'px';
        
        const angle = Math.random() * Math.PI * 2;
        const velocity = 150 + Math.random() * 250;
        const tx = Math.cos(angle) * velocity;
        const ty = Math.sin(angle) * velocity - (Math.random() * 200 + 100);
        
        particle.style.setProperty('--translate', `translate(${tx}px, ${ty}px)`);
        document.body.appendChild(particle);
        
        setTimeout(() => particle.remove(), 1000);
    }
}

// 3D Tilt Effect
document.querySelectorAll('.glass-card').forEach(card => {
    card.addEventListener('mousemove', e => {
        const rect = card.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        const centerX = rect.width / 2;
        const centerY = rect.height / 2;
        const rotateX = ((y - centerY) / centerY) * -5;
        const rotateY = ((x - centerX) / centerX) * 5;
        
        card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale3d(1.01, 1.01, 1.01)`;
    });
    
    card.addEventListener('mouseleave', () => {
        card.style.transform = `perspective(1000px) rotateX(0deg) rotateY(0deg) scale3d(1, 1, 1)`;
    });
});

