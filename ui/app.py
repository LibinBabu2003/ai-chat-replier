import streamlit as st
import requests
import pandas as pd
from typing import List, Dict, Any

# --- Configuration ---
BACKEND_URL = "https://chat-replier-backend.onrender.com"
API_GENERATE = f"{BACKEND_URL}/generate_reply"
API_SAVE = f"{BACKEND_URL}/save_reply"
API_HISTORY = f"{BACKEND_URL}/get_history"
API_PERSONAS = f"{BACKEND_URL}/personas"

# --- Page Setup ---
st.set_page_config(page_title="Level 3 Chat Replier", layout="wide")
st.title("🤖 Level 3 AI Chat Replier")
st.markdown("A personalized assistant that adapts its reply style to different people.")

# --- Initialize Session State ---
if 'personas' not in st.session_state:
    st.session_state.personas = []
if 'ai_reply' not in st.session_state:
    st.session_state.ai_reply = ""
if 'detected_emotion' not in st.session_state:
    st.session_state.detected_emotion = ""
if 'user_message' not in st.session_state:
    st.session_state.user_message = ""
if 'selected_persona_name' not in st.session_state:
    st.session_state.selected_persona_name = "Default"

# --- Functions to call the backend ---

def load_personas():
    """Loads personas from the backend and stores them in the session state."""
    try:
        response = requests.get(API_PERSONAS, timeout=10)
        response.raise_for_status()
        st.session_state.personas = response.json()
    except requests.exceptions.RequestException as e:
        st.sidebar.error(f"Failed to load personas: {e}")
        st.session_state.personas = [{"name": "Default", "examples": []}]

def save_personas_to_api():
    """Saves the current list of personas from session state to the backend."""
    try:
        response = requests.post(API_PERSONAS, json=st.session_state.personas, timeout=10)
        response.raise_for_status()
        st.toast("✅ Personas saved!")
    except requests.exceptions.RequestException as e:
        st.sidebar.error(f"Failed to save personas: {e}")

# (Other API functions are updated to handle new data structures)
def get_reply_from_api(user_input, persona, subtle_hint, emotion_override=None):
    payload = {
        "user_message": user_input,
        "persona": persona,
        "subtle_hint": subtle_hint,
        "emotion_override": emotion_override
    }
    try:
        response = requests.post(API_GENERATE, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        st.session_state.ai_reply = data.get("ai_reply", "No reply content.")
        st.session_state.detected_emotion = data.get("detected_emotion", "N/A")
    except requests.exceptions.RequestException as e:
        st.error(f"Error connecting to backend: {e}")

# (save_chat_to_api and get_history_from_api remain largely the same)
def save_chat_to_api(user_input, ai_reply, emotion):
    payload = {"user_message": user_input, "ai_reply": ai_reply, "emotion": emotion}
    try:
        requests.post(API_SAVE, json=payload, timeout=30).raise_for_status()
        st.toast("✅ Chat saved successfully!")
        st.cache_data.clear()
    except requests.exceptions.RequestException as e:
        st.error(f"Error saving chat: {e}")

@st.cache_data(ttl=3600)
def get_history_from_api():
    try:
        response = requests.get(API_HISTORY, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.sidebar.error(f"Could not load history: {e}")
        return []

# --- Load Personas on first run ---
if not st.session_state.personas:
    load_personas()

# --- Main Chat Interface ---
st.header("Chat Interface")

# NEW: Persona Selector
persona_names = [p['name'] for p in st.session_state.personas]
selected_persona_name = st.selectbox(
    "Replying To:",
    options=persona_names,
    key="selected_persona_name_widget"
)
st.session_state.selected_persona_name = selected_persona_name
selected_persona = next((p for p in st.session_state.personas if p['name'] == selected_persona_name), None)

user_input = st.text_area("Enter the message you received:", height=100)
# NEW: Subtle Hint Input
subtle_hint = st.text_input("Subtle Hint to Include (Optional):", placeholder="e.g., mention the movie on Friday")

# (Emotion override dropdown is the same)
emotions = ["auto-detect", "joy", "sadness", "anger", "fear", "surprise", "love"]
emotion_override = st.selectbox("Manually select emotion (optional):", options=emotions)

if st.button("Generate Reply Suggestion", type="primary"):
    if user_input and selected_persona:
        st.session_state.user_message = user_input
        with st.spinner(f"🧠 Thinking of a reply for {selected_persona_name}..."):
            emotion_to_send = None if emotion_override == "auto-detect" else emotion_override
            hint_to_send = subtle_hint if subtle_hint else None
            get_reply_from_api(user_input, selected_persona, hint_to_send, emotion_to_send)
            if 'ai_reply' in st.session_state:
                st.session_state.edited_ai_reply = st.session_state.ai_reply
    else:
        st.warning("Please enter a message and select a persona.")

# (Display area is the same, but now it uses the new logic)
if st.session_state.ai_reply:
    st.markdown("---")
    st.subheader(f"AI Suggested Reply (for {st.session_state.selected_persona_name})")
    st.info(f"Detected Emotion: **{st.session_state.detected_emotion}**")
    edited_reply = st.text_area("You can edit the reply here:", value=st.session_state.ai_reply, height=150, key="edited_ai_reply")
    if st.button("Save Chat to History"):
        # ... (save logic is the same) ...
        save_chat_to_api(st.session_state.user_message, edited_reply, st.session_state.detected_emotion)
        st.rerun()

# --- SIDEBAR ---

# --- NEW: Persona Management ---
with st.sidebar.expander("👤 Manage Personas", expanded=True):
    st.subheader("Add or Remove Personas")

    # Display existing personas and a delete button for each
    for i, persona in enumerate(st.session_state.personas):
        if persona['name'] != "Default": # The Default persona cannot be deleted
            col1, col2 = st.columns([3, 1])
            with col1:
                st.text(persona['name'])
            with col2:
                if st.button("❌", key=f"delete_{i}"):
                    st.session_state.personas.pop(i)
                    save_personas_to_api()
                    st.rerun()

    st.markdown("---")
    st.subheader("Add New Persona")
    new_persona_name = st.text_input("Persona Name (e.g., Alex - Close Friend)")
    
    st.markdown("**Training Examples (Optional but Recommended)**")
    st.caption("Provide 3-4 examples of your chat style with this person.")
    
    examples = []
    for i in range(4):
        col1, col2 = st.columns(2)
        with col1:
            user_ex = st.text_input(f"Example Message From Them {i+1}", key=f"user_ex_{i}")
        with col2:
            reply_ex = st.text_input(f"Your Example Reply {i+1}", key=f"reply_ex_{i}")
        if user_ex and reply_ex:
            examples.append({"user": user_ex, "reply": reply_ex})

    if st.button("Save New Persona"):
        if new_persona_name and not any(p['name'] == new_persona_name for p in st.session_state.personas):
            st.session_state.personas.append({"name": new_persona_name, "examples": examples})
            save_personas_to_api()
            st.success(f"Persona '{new_persona_name}' added!")
            st.rerun()
        else:
            st.error("Persona name cannot be empty or a duplicate.")

# --- Chat History Display ---
with st.sidebar.expander("📜 Chat History"):
    if st.button("Refresh History"):
        st.cache_data.clear()

    # (display_history function is the same, just placed inside the expander)
    history = get_history_from_api()
    if history:
        df = pd.DataFrame(history)
        df = df.sort_values(by="timestamp", ascending=False)
        df['timestamp'] = pd.to_datetime(df['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
        st.dataframe(df[['timestamp', 'emotion', 'user_message', 'ai_reply']], hide_index=True)
    else:
        st.info("No chat history found.")

