class ContextManager:
    def __init__(self):
        self.resume = ""
        self.history = []

    def update_resume(self, resume_text: str):
        """Updates the candidate's resume text."""
        self.resume = resume_text

    def add_interaction(self, speaker: str, text: str):
        """Adds a line of conversation to the history."""
        self.history.append({"speaker": speaker, "text": text})
        # Keep only the last 10 interactions to manage context window size
        if len(self.history) > 10:
            self.history = self.history[-10:]

    def get_context_string(self) -> str:
        """Returns the conversation history as a formatted string."""
        context_str = ""
        for entry in self.history:
            context_str += f"{entry['speaker']}: {entry['text']}\n"
        return context_str

    def get_resume(self) -> str:
        """Returns the current resume text."""
        return self.resume

    def clear_history(self):
        """Clears the conversation history."""
        self.history = []

# Global instance to be used across the application
context_manager = ContextManager()
