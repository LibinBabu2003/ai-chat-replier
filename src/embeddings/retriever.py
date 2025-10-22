import faiss
import numpy as np
import os
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional

class FaissRetriever:
    """
    Handles loading a FAISS index and retrieving similar messages.
    """
    def __init__(self, index_path: str = 'data/chat_history.index', model_name: str = 'all-MiniLM-L6-v2'):
        # Adjust path to be relative to the project root
        self.index_path = os.path.join(os.path.dirname(__file__), '..', '..', index_path)
        self.model = None
        self.index = None
        
        try:
            print("Loading sentence transformer model for retrieval...")
            self.model = SentenceTransformer(model_name)
            self.load_index()
        except Exception as e:
            print(f"Error initializing FaissRetriever: {e}")
            print("The model or index might not be available yet. This is expected on first run.")

    def load_index(self):
        """Loads the FAISS index from disk."""
        try:
            if os.path.exists(self.index_path):
                print("Loading FAISS index...")
                self.index = faiss.read_index(self.index_path)
            else:
                self.index = None
                print("FAISS index not found. It will be created after the first chat is saved.")
        except Exception as e:
            print(f"Error loading FAISS index: {e}")
            self.index = None

    def retrieve_similar(self, query_text: str, k: int = 3) -> List[Dict[str, Any]]:
        """
        Finds the top-k most similar messages from the index.
        Note: This function expects the `all_chats` list to be passed in, as the index
        only stores vectors, not the original text.
        """
        # The actual chat data must be loaded fresh from the DB to be current
        from db.chat_manager import ChatManager
        chat_manager = ChatManager()
        all_chats = chat_manager.load_chats()

        if self.index is None or self.model is None or not all_chats:
            print("Index or model not loaded, or index is empty. Skipping retrieval.")
            return []

        try:
            # Note: The number of items in all_chats might be different from the index
            # if the index hasn't been rebuilt yet. For simplicity, we assume they are aligned
            # after a save operation.
            
            query_vector = self.model.encode([query_text])
            distances, indices = self.index.search(query_vector, k)
            
            retrieved = []
            for i in range(len(indices[0])):
                idx = indices[0][i]
                if idx != -1 and idx < len(all_chats):
                    # We reverse the chat list because embeddings are built from it directly.
                    # This ensures the index matches the correct chat item.
                    retrieved.append(all_chats[idx])
            
            return retrieved
        except Exception as e:
            print(f"Error during FAISS search: {e}")
            return []

