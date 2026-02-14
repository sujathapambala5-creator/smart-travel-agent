const chatWindow = document.getElementById('chat-window');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const itineraryContent = document.getElementById('itinerary-content');

// Simple Session ID generator
const sessionId = "session-" + Math.random().toString(36).substring(2, 15);

function addMessage(text, isUser) {
    const div = document.createElement('div');
    div.className = isUser ? 'message user-message' : 'message bot-message';
    div.innerText = text; // Secure from XSS for now
    chatWindow.appendChild(div);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

function renderItinerary(markdown) {
    // Simple simplistic markdown parser for V1
    const html = markdown
        .replace(/^# (.*$)/gim, '<h1>$1</h1>')
        .replace(/^## (.*$)/gim, '<h2>$1</h2>')
        .replace(/^\*\* (.*) \*\*$/gim, '<strong>$1</strong>')
        .replace(/\*\*(.*?)\*\*/gim, '<strong>$1</strong>')
        .replace(/\n/gim, '<br>');

    itineraryContent.innerHTML = html;
    itineraryContent.classList.remove('empty-state');

    // Add a flash effect
    // Add a flash effect
    itineraryContent.style.animation = 'none';
    itineraryContent.offsetHeight; /* trigger reflow */
    itineraryContent.style.animation = 'fadeIn 1s ease';
}

function downloadPDF() {
    const element = document.getElementById('itinerary-content');
    if (element.classList.contains('empty-state')) {
        alert("Create an itinerary first!");
        return;
    }

    // Options for html2pdf
    const opt = {
        margin: 1,
        filename: 'my-trip-itinerary.pdf',
        image: { type: 'jpeg', quality: 0.98 },
        html2canvas: { scale: 2 },
        jsPDF: { unit: 'in', format: 'letter', orientation: 'portrait' }
    };

    // --- FLASH METHOD: Toggle Class, Print, Revert ---
    // This is more reliable for html2canvas visibility than off-screen cloning

    // 1. apply print mode
    element.classList.add('print-mode');

    // 2. Generate PDF
    html2pdf().set(opt).from(element).save().then(function () {
        // 3. Cleanup
        element.classList.remove('print-mode');
    });
}

const downloadBtn = document.getElementById('download-btn');
if (downloadBtn) {
    downloadBtn.addEventListener('click', downloadPDF);
}

async function sendMessage() {
    const text = userInput.value.trim();
    if (!text) return;

    // 1. UI Update
    addMessage(text, true);
    userInput.value = '';

    // Loading indicator
    const loadingDiv = document.createElement('div');
    loadingDiv.className = 'message bot-message';
    loadingDiv.innerText = 'Thinking...';
    chatWindow.appendChild(loadingDiv);
    chatWindow.scrollTop = chatWindow.scrollHeight;

    // 2. API Call
    try {
        const response = await fetch('http://127.0.0.1:8000/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message: text,
                session_id: sessionId
            })
        });

        const data = await response.json();

        // Remove loading
        chatWindow.removeChild(loadingDiv);

        // 3. Show Bot Response
        addMessage(data.response, false);

        // 4. Update Itinerary if exists
        if (data.itinerary) {
            renderItinerary(data.itinerary);
        }

    } catch (error) {
        chatWindow.removeChild(loadingDiv);
        addMessage("Error: Could not connect to server. Is it running?", false);
        console.error(error);
    }
}

sendBtn.addEventListener('click', sendMessage);
userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') sendMessage();
});
