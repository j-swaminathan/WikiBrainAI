const apiBase = "http://127.0.0.1:8000";

// --- UI Navigation Helpers ---
function showSection(id) {
    // Hide all sections and nav
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    document.getElementById('nav-buttons').style.display = 'none';
    // Show target
    document.getElementById(id).classList.add('active');
}

function showHome() {
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    document.getElementById('nav-buttons').style.display = 'block';
}

// --- Event Listeners ---

// Navigation
document.getElementById('ask-nav').addEventListener('click', () => showSection('ask-section'));

document.getElementById('ingest-nav').addEventListener('click', () => {
    chrome.storage.local.get(['token'], (result) => {
        if (result.token) {
            showSection('main-controls');
        } else {
            showSection('login-section');
        }
    });
});

// Back Buttons
document.getElementById('back-from-ask').addEventListener('click', showHome);
document.getElementById('back-from-login').addEventListener('click', showHome);
document.getElementById('back-from-ingest').addEventListener('click', showHome);

// --- Backend Actions ---

// 1. ASK
document.getElementById('submit-ask').addEventListener('click', async () => {
    const question = document.getElementById('question-input').value;
    const responseText = document.getElementById('response-text');
    if(!question) return;

    responseText.innerText = "Searching Pinecone & Gemini...";

    try {
        const response = await fetch(`${apiBase}/ask`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question: question })
        });
        const data = await response.json();
        responseText.innerText = data.answer;
    } catch (error) {
        responseText.innerText = "Error: Backend is offline.";
    }
});

// 2. LOGIN
document.getElementById('submit-login').addEventListener('click', async () => {
    const user = document.getElementById('username').value;
    const pass = document.getElementById('password').value;

    const formData = new FormData();
    formData.append('username', user);
    formData.append('password', pass);

    try {
        const response = await fetch(`${apiBase}/login`, {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            const data = await response.json();
            chrome.storage.local.set({ 'token': data.access_token });
            showSection('main-controls');
        } else {
            alert("Invalid credentials.");
        }
    } catch (e) {
        alert("Connection error.");
    }
});

// 3. INGEST (Protected)
document.getElementById('submit-ingest').addEventListener('click', async () => {
    const topic = document.getElementById('topic-input').value;
    const { token } = await chrome.storage.local.get('token');

    try {
        const response = await fetch(`${apiBase}/ingest`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ topic: topic })
        });

        if (response.status === 401) {
            alert("Session expired. Please login again.");
            chrome.storage.local.remove('token');
            showSection('login-section');
            return;
        }

        const result = await response.json();
        alert(result.message);
    } catch (e) {
        alert("Failed to start ingestion.");
    }
});

// 4. LOGOUT
document.getElementById('logout-btn').addEventListener('click', () => {
    chrome.storage.local.remove('token', () => {
        showHome();
        alert("Logged out.");
    });
});