import sys
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

# --- Path Correction ---
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.chat_manager import ChatManager
from emotion.detect_emotion import EmotionDetector
from embeddings.retriever import FaissRetriever
from generation.generate_reply import ReplyGenerator
from embeddings.build_embeddings import build_and_save_index

# --- FastAPI App Initialization ---
app = FastAPI(title="Level 3 AI Chat Replier API")

# --- Global Service Instances (Initialized to None) ---
chat_manager: Optional[ChatManager] = None
emotion_detector: Optional[EmotionDetector] = None
retriever: Optional[FaissRetriever] = None
reply_generator: Optional[ReplyGenerator] = None
services_initialized_successfully = False

@app.on_event("startup")
async def startup_event():
    """Initializes all services when the API server starts."""
    global chat_manager, emotion_detector, retriever, reply_generator, services_initialized_successfully
    try:
        print("--- Initializing Services ---")
        chat_manager = ChatManager()
        emotion_detector = EmotionDetector()
        reply_generator = ReplyGenerator()
        
        if chat_manager.load_chats():
            build_and_save_index()
        
        retriever = FaissRetriever() 
        services_initialized_successfully = True
        print("--- All services initialized successfully. Server is ready. ---")

    except Exception as e:
        print(f"================ FATAL STARTUP ERROR ================")
        print(f"Could not initialize services: {e}")
        print(f"=====================================================")
        services_initialized_successfully = False

# --- API Models (Data Contracts) for Level 3 ---

class PersonaExample(BaseModel):
    user: str
    reply: str

class Persona(BaseModel):
    name: str
    examples: List[PersonaExample] = Field(default_factory=list)

class GenerateRequest(BaseModel):
    user_message: str
    persona: Persona
    subtle_hint: Optional[str] = None
    emotion_override: Optional[str] = None

class GenerateResponse(BaseModel):
    ai_reply: str
    detected_emotion: str

class SaveRequest(BaseModel):
    user_message: str
    ai_reply: str
    emotion: str

# --- API Endpoints ---

@app.post("/generate_reply", response_model=GenerateResponse)
async def generate_reply_endpoint(request: GenerateRequest):
    if not services_initialized_successfully:
        raise HTTPException(status_code=503, detail="Server is in a failed state.")
    
    emotion = request.emotion_override or emotion_detector.detect_emotion(request.user_message)
    similar_chats = retriever.retrieve_similar(request.user_message)
    
    ai_reply = reply_generator.generate_reply(
        user_message=request.user_message,
        emotion=emotion,
        similar_messages=similar_chats,
        persona=request.persona.dict(),
        subtle_hint=request.subtle_hint
    )

    if not ai_reply:
        raise HTTPException(status_code=500, detail="AI failed to generate a reply.")

    return GenerateResponse(ai_reply=ai_reply, detected_emotion=emotion)

@app.post("/save_reply")
async def save_reply_endpoint(request: SaveRequest):
    if not services_initialized_successfully:
        raise HTTPException(status_code=503, detail="Server is in a failed state.")
    
    chat_manager.save_chat(request.user_message, request.ai_reply, request.emotion)
    build_and_save_index()
    retriever.load_index()
    
    return {"status": "success"}

@app.get("/get_history")
async def get_history_endpoint() -> List[dict]:
    if not chat_manager: return [{"error": "Server is in a failed state."}]
    return chat_manager.load_chats()

# --- NEW Persona Management Endpoints (Corrected) ---

@app.get("/personas", response_model=List[Persona])
async def get_personas_endpoint():
    """Returns the list of all saved personas."""
    if not chat_manager: raise HTTPException(status_code=503, detail="Server is in a failed state.")
    return chat_manager.load_personas()

@app.post("/personas")
async def save_personas_endpoint(personas: List[Persona]):
    """Receives the full list of personas and saves/overwrites the JSON file."""
    if not chat_manager: raise HTTPException(status_code=503, detail="Server is in a failed state.")
    try:
        personas_dict = [p.dict() for p in personas]
        chat_manager.save_personas(personas_dict)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

