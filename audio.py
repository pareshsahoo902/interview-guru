import asyncio
import queue
import sys
import numpy as np
import sounddevice as sd
import whisper

# Load Whisper model globally to avoid reloading
print("Loading Whisper model (this might take a moment)...")
try:
    model = whisper.load_model("base.en") # Use a small English model for speed
    print("Whisper model loaded.")
except Exception as e:
    print(f"Failed to load Whisper model: {e}")
    model = None

# Audio recording parameters
SAMPLE_RATE = 16000
BLOCK_SIZE = 16000 * 2  # 2 seconds of audio per block

# Queue to communicate between the audio callback and the processing task
audio_queue = queue.Queue()

def audio_callback(indata, frames, time, status):
    """This is called (from a separate thread) for each audio block."""
    if status:
        print(status, file=sys.stderr)
    # Put the audio data into the queue
    audio_queue.put(indata.copy())

async def process_audio_stream(on_question_detected_callback):
    """
    Continuously processes audio from the queue, transcribes it,
    and looks for questions.
    """
    if model is None:
        print("Whisper model is not loaded. Audio processing cannot start.")
        return

    accumulated_text = ""
    loop = asyncio.get_running_loop()

    try:
        # Start the input stream
        with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype='float32', callback=audio_callback, blocksize=BLOCK_SIZE):
            print("Microphone recording started...")
            while True:
                # Get audio block from queue (non-blocking in async context via executor)
                try:
                    indata = await loop.run_in_executor(None, audio_queue.get, True, 1.0)
                except queue.Empty:
                    continue

                # Whisper expects 1D array
                audio_data = np.squeeze(indata)

                # Transcribe
                def _transcribe():
                    return model.transcribe(audio_data, fp16=False)["text"]

                text = await loop.run_in_executor(None, _transcribe)
                text = text.strip()

                if text:
                    print(f"Transcribed: {text}")
                    accumulated_text += " " + text

                    # Simple heuristic: if we see a question mark, treat accumulated text as a question
                    if "?" in accumulated_text:
                        question = accumulated_text.strip()
                        print(f"--- Question Detected: {question} ---")
                        # Trigger callback asynchronously to not block the STT loop
                        asyncio.create_task(on_question_detected_callback(question))
                        # Reset accumulator
                        accumulated_text = ""
                    elif len(accumulated_text) > 500:
                        # Prevent accumulator from growing infinitely if no question mark is found
                        accumulated_text = accumulated_text[-250:]

    except Exception as e:
        print(f"Error in audio processing: {e}")
