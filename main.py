import asyncio
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from context import context_manager
from llm import query_llm
from ocr import capture_screen_and_ocr, extract_questions_from_text
from audio import process_audio_stream
import uvicorn

app = FastAPI(title="Local Interview Copilot")

# Allow CORS for local testing if needed
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in list(self.active_connections):
            try:
                await connection.send_text(json.dumps(message))
            except Exception as e:
                print(f"Error broadcasting to a client: {e}")
                self.disconnect(connection)

manager = ConnectionManager()

async def handle_detected_question(question: str):
    """
    Callback function triggered when a question is detected (via audio or OCR).
    """
    print(f"Processing question: {question}")
    # Add to context history
    context_manager.add_interaction("Interviewer", question)

    # Query LLM
    resume = context_manager.get_resume()
    history = context_manager.get_context_string()
    answer = await query_llm(question, resume, history)

    # Add answer to history
    context_manager.add_interaction("Candidate", answer)
    print(f"Generated Answer: {answer}")

    # Broadcast to phone client
    message = {
        "type": "answer",
        "question": question,
        "answer": answer
    }
    await manager.broadcast(message)

async def ocr_loop():
    """
    Background task to periodically run OCR and check for questions.
    """
    recent_questions = set()
    while True:
        await asyncio.sleep(5) # Run OCR every 5 seconds
        text = await capture_screen_and_ocr()
        questions = extract_questions_from_text(text)
        for q in questions:
            if q not in recent_questions:
                print(f"--- OCR Question Detected: {q} ---")
                await handle_detected_question(q)
                recent_questions.add(q)
                # Keep the set from growing indefinitely
                if len(recent_questions) > 50:
                    # just keep the 25 most recently added (this is a simplified clear)
                    recent_questions.clear()

@app.on_event("startup")
async def startup_event():
    # Start background tasks
    asyncio.create_task(process_audio_stream(handle_detected_question))
    asyncio.create_task(ocr_loop())

@app.websocket("/ws/answers")
async def websocket_endpoint(websocket: WebSocket):
    # Retrieve resume from query parameters if provided
    resume_param = websocket.query_params.get("resume")
    if resume_param:
        context_manager.update_resume(resume_param)
        print("Resume updated via WebSocket connection.")

    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive, can also receive config updates here
            data = await websocket.receive_text()
            try:
                payload = json.loads(data)
                if payload.get("type") == "update_resume":
                    context_manager.update_resume(payload.get("resume", ""))
                    print("Resume updated.")
            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket)

# Mount static files last so it doesn't override API routes
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
