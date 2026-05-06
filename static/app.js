let ws;

const connectBtn = document.getElementById('connect-btn');
const disconnectBtn = document.getElementById('disconnect-btn');
const resumeInput = document.getElementById('resume-input');
const statusDiv = document.getElementById('status');
const setupSection = document.getElementById('setup-section');
const interviewSection = document.getElementById('interview-section');
const feedDiv = document.getElementById('feed');

function updateStatus(connected) {
    if (connected) {
        statusDiv.textContent = "Connected";
        statusDiv.className = "status-connected";
        setupSection.style.display = "none";
        interviewSection.style.display = "block";
    } else {
        statusDiv.textContent = "Disconnected";
        statusDiv.className = "status-disconnected";
        setupSection.style.display = "block";
        interviewSection.style.display = "none";
    }
}

connectBtn.addEventListener('click', () => {
    const resume = encodeURIComponent(resumeInput.value.trim());

    // Construct WebSocket URL
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const host = window.location.host;
    let wsUrl = `${protocol}//${host}/ws/answers`;

    if (resume) {
        wsUrl += `?resume=${resume}`;
    }

    ws = new WebSocket(wsUrl);

    ws.onopen = () => {
        console.log("WebSocket connected.");
        updateStatus(true);
        // Clear placeholder if it exists
        const placeholder = feedDiv.querySelector('.placeholder-text');
        if (placeholder) {
            placeholder.remove();
        }
    };

    ws.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            if (data.type === "answer") {
                appendQA(data.question, data.answer);
            }
        } catch (e) {
            console.error("Error parsing message: ", e);
        }
    };

    ws.onclose = () => {
        console.log("WebSocket disconnected.");
        updateStatus(false);
    };

    ws.onerror = (err) => {
        console.error("WebSocket error: ", err);
        ws.close();
    };
});

disconnectBtn.addEventListener('click', () => {
    if (ws) {
        ws.close();
    }
});

function appendQA(question, answer) {
    const card = document.createElement('div');
    card.className = 'qa-card';

    const qEl = document.createElement('p');
    qEl.className = 'q-text';
    qEl.textContent = `Q: ${question}`;

    const aEl = document.createElement('p');
    aEl.className = 'a-text';
    aEl.textContent = `A: ${answer}`;

    card.appendChild(qEl);
    card.appendChild(aEl);

    feedDiv.appendChild(card);

    // Auto-scroll to bottom
    feedDiv.scrollTop = feedDiv.scrollHeight;
}
