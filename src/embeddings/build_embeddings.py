import faiss
import numpy as np
import os
from sentence_transformers import SentenceTransformer

# This robust path logic is correct and stays the same.
_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.dirname(os.path.dirname(_CURRENT_DIR))
DATA_DIR = os.path.join(_PROJECT_ROOT, 'data')
CHAT_HISTORY_PATH = os.path.join(DATA_DIR, 'chat_history.json')
FAISS_INDEX_PATH = os.path.join(DATA_DIR, 'chat_history.index')

def build_and_save_index(model_name: str = 'all-MiniLM-L6-v2'):
    """
    Loads chat history, generates embeddings, builds a FAISS index, and saves it.
    """
    # This local import is necessary to prevent circular dependency errors.
    from db.chat_manager import ChatManager
    
    try:
        print("Loading chat history for index build...")
        
        # --- THIS IS THE FINAL, CRITICAL FIX ---
        # The new ChatManager finds its own paths, so we no longer pass any arguments here.
        chat_manager = ChatManager()
        # ----------------------------------------

        chats = chat_manager.load_chats()

        if not chats:
            print("Chat history is empty. Skipping index build.")
            if os.path.exists(FAISS_INDEX_PATH):
                os.remove(FAISS_INDEX_PATH)
            return

        user_messages = [chat['user_message'] for chat in chats]
        print(f"Loading sentence transformer model: {model_name}...")
        model = SentenceTransformer(model_name)
        
        print("Generating embeddings...")
        embeddings = model.encode(user_messages, convert_to_tensor=False).astype('float32')
        
        index = faiss.IndexFlatL2(embeddings.shape[1])
        index.add(embeddings)
        
        os.makedirs(DATA_DIR, exist_ok=True)
        faiss.write_index(index, FAISS_INDEX_PATH)
        print(f"FAISS index built and saved successfully with {index.ntotal} entries.")

    except Exception as e:
        print(f"FATAL ERROR during index building: {e}")
        raise e

