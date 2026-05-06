# Local Interview Copilot (1-Day MVP)

This project is a **local real-time interview assistant**. It listens to your microphone, detects interview questions, and uses an AI model to suggest answers, which are displayed on your phone via a LAN WebSocket connection.

## Features
- **Real-time STT:** Transcribes audio using OpenAI Whisper (offline).
- **Question Detection:** Identifies likely questions and forwards them to the AI.
- **OCR (Optional):** Captures your screen periodically to find questions visually.
- **AI Answers:** Uses GPT-4o-mini to generate candidate-style answers.
- **Phone Client:** A simple web-based UI that shows answers via WebSocket.
- **Privacy:** Audio and OCR processing is local; only the LLM prompt is sent externally.

## Components
- **Python Backend:** FastAPI app (`main.py`) serving static files and WS.
- **Audio Module:** Captures mic audio (`audio.py`) and transcribes.
- **OCR Module:** Captures screen text using Tesseract (`ocr.py`).
- **LLM Module:** Sends prompts to OpenAI (`llm.py`) and returns answers.
- **Context Module:** Keeps track of resume and past Q/A (`context.py`).
- **Phone Client:** `static/index.html` + `static/app.js` connects via WebSocket.

## Installation
1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. (Optional, for OCR) Install Tesseract OCR on your system.
3. Obtain an OpenAI API key and create a `.env` file or export it as an environment variable:
   ```bash
   export OPENAI_API_KEY="your-api-key"
   ```
4. Run the server:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

## Usage
1. On your phone (connected to same Wi-Fi), open `http://<laptop-IP>:8000/` in a browser.
2. Enter your resume and click "Connect & Start".
3. Speak or start an interview. When a question is asked (indicated by a "?"), the assistant will generate an answer and it will appear on the phone screen.

## Security
- All data stays on local network except for the LLM inference.
- Use at your own risk – intended for mock interviews or learning.
