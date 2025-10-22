import json
import os
from datetime import datetime
from typing import List, Dict, Any

# --- This is a new, more robust way to handle file paths ---
# Get the absolute path of this file's directory (e.g., .../src/db)
_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
# Go up two levels to find the project's root directory (e.g., .../level2-chat-replier)
_PROJECT_ROOT = os.path.dirname(os.path.dirname(_CURRENT_DIR))
DATA_DIR = os.path.join(_PROJECT_ROOT, 'data')
# -----------------------------------------------------------

class ChatManager:
    """
    Handles saving and loading BOTH chat messages and persona definitions
    from their respective JSON files.
    """
    def __init__(self):
        self.history_filepath = os.path.join(DATA_DIR, 'chat_history.json')
        self.personas_filepath = os.path.join(DATA_DIR, 'personas.json')
        self._ensure_files_exist()

    def _ensure_files_exist(self):
        """
        Creates the data directory and necessary JSON files if they don't exist.
        """
        os.makedirs(DATA_DIR, exist_ok=True)
        if not os.path.exists(self.history_filepath):
            with open(self.history_filepath, 'w', encoding='utf-8') as f:
                json.dump([], f)
        if not os.path.exists(self.personas_filepath):
            # Create a default persona if the file is missing
            with open(self.personas_filepath, 'w', encoding='utf-8') as f:
                json.dump([{"name": "Default", "examples": []}], f, indent=4)

    # --- Methods for Chat History ---
    def load_chats(self) -> List[Dict[str, Any]]:
        """Loads all chat messages from the chat_history.json file."""
        try:
            with open(self.history_filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def save_chat(self, user_message: str, ai_reply: str, emotion: str):
        """Appends a new chat message to the chat_history.json file."""
        chats = self.load_chats()
        new_chat = {
            "timestamp": datetime.now().isoformat(),
            "user_message": user_message,
            "ai_reply": ai_reply,
            "emotion": emotion
        }
        chats.append(new_chat)
        with open(self.history_filepath, 'w', encoding='utf-8') as f:
            json.dump(chats, f, indent=4)

    # --- NEW Methods for Personas ---
    def load_personas(self) -> List[Dict[str, Any]]:
        """
        Loads all persona definitions from the personas.json file.
        
        Returns:
            A list of persona dictionaries, e.g., [{"name": "Alex", "examples": [...]}]
        """
        try:
            with open(self.personas_filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            # Return a default persona if loading fails
            return [{"name": "Default", "examples": []}]

    def save_personas(self, personas: List[Dict[str, Any]]):
        """
        Overwrites the personas.json file with an updated list of personas.

        Args:
            personas (List[Dict[str, Any]]): The full, updated list of personas to save.
        """
        with open(self.personas_filepath, 'w', encoding='utf-8') as f:
            json.dump(personas, f, indent=4)

