import json
import os
from datetime import datetime
from typing import List, Dict, Any

class ChatManager:
    """
    Handles saving and loading chat messages from a JSON file.
    """
    def __init__(self, filepath: str = 'data/chat_history.json'):
        self.filepath = filepath
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """
        Creates the data directory and chat history file if they don't exist.
        """
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        if not os.path.exists(self.filepath):
            with open(self.filepath, 'w') as f:
                json.dump([], f)

    def load_chats(self) -> List[Dict[str, Any]]:
        """
        Loads all chat messages from the JSON file.

        Returns:
            List[Dict[str, Any]]: A list of chat dictionaries.
        """
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def save_chat(self, user_message: str, ai_reply: str, emotion: str):
        """
        Appends a new chat message to the JSON file.

        Args:
            user_message (str): The user's message.
            ai_reply (str): The AI's reply.
            emotion (str): The detected emotion for the user's message.
        """
        chats = self.load_chats()
        
        new_chat = {
            "timestamp": datetime.now().isoformat(),
            "user_message": user_message,
            "ai_reply": ai_reply,
            "emotion": emotion
        }
        
        chats.append(new_chat)
        
        with open(self.filepath, 'w', encoding='utf-8') as f:
            json.dump(chats, f, indent=4)

