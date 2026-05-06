import asyncio
from PIL import ImageGrab
import pytesseract

async def capture_screen_and_ocr() -> str:
    """
    Captures the primary screen and runs OCR to extract text.
    Returns the extracted text.
    """
    try:
        # Run in a separate thread to avoid blocking the event loop
        loop = asyncio.get_running_loop()

        def _grab_and_ocr():
            # Grab full screen (works best on Windows/macOS with proper permissions)
            # In some Linux environments without X, this might fail.
            screenshot = ImageGrab.grab()
            text = pytesseract.image_to_string(screenshot)
            return text

        text = await loop.run_in_executor(None, _grab_and_ocr)
        return text.strip()
    except Exception as e:
        print(f"OCR Error: {e}")
        return ""

def extract_questions_from_text(text: str) -> list[str]:
    """
    Simple heuristic to find questions in OCR text.
    Looks for sentences ending in '?'.
    """
    if not text:
        return []

    questions = []
    # Split by newlines or rudimentary sentence boundaries
    lines = text.replace('\n', ' ').split('. ')
    for line in lines:
        line = line.strip()
        if '?' in line:
            # Extract up to the first question mark
            parts = line.split('?')
            question_candidate = parts[0] + '?'
            # Filter out very short or very long strings
            if 10 < len(question_candidate) < 500:
                 questions.append(question_candidate.strip())

    return questions
