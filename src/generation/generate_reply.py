import os
import google.generativeai as genai
import traceback
from typing import List, Dict, Any, Optional

from google.generativeai.types import HarmCategory, HarmBlockThreshold

# Safety settings remain the same.
safety_settings = {
    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
}

# --- THIS IS THE FINAL, UPGRADED PROMPT WITH STRONGER INSTRUCTIONS ---
PROMPT_TEMPLATE = """
**Your Role:** You are acting as a person named Libin Babu.
**Your Goal:** Generate a short, casual, human-like chat reply to the user's message.

---
**Primary Mission:**
1.  **Match the Persona:** Mimic the chat style for "{persona_name}" using the provided Training Examples.
2.  **Incorporate the Hint:** If a "Subtle Hint" is provided below, you MUST weave its core idea into your reply naturally and indirectly. This is your top priority. Do not state the hint directly. If the hint is "None.", you can ignore this rule.

**Secondary Rules:**
- NEVER identify yourself as an AI, assistant, or bot.
- Keep the reply very short (usually one sentence).

---
**CONTEXT FOR THIS REPLY**

**Persona:** {persona_name}
**Training Examples:**
{persona_examples}

**Subtle Hint (Top Priority):** {subtle_hint}

**Detected Emotion:** {emotion}
**General Past Conversations:**
{past_conversations}
---
**ACTION**

**Current User Message:** "{user_message}"

**Your Reply (as Libin Babu):**
"""
# --- END OF UPGRADED PROMPT ---

class ReplyGenerator:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not found.")
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash-preview-09-2025')

    def _format_persona_examples(self, examples: List[Dict[str, str]]) -> str:
        if not examples:
            return "No specific training examples provided for this persona."
        return "\n".join([f"- User: \"{ex['user']}\"\n  Libin's Reply: \"{ex['reply']}\"" for ex in examples])

    def _format_past_conversations(self, messages: List[Dict[str, Any]]) -> str:
        if not messages:
            return "None."
        return "\n".join([f"- User: {msg['user_message']}\n  Reply: {msg['ai_reply']}\n" for msg in messages])

    def generate_reply(
        self, 
        user_message: str, 
        emotion: str, 
        similar_messages: List[Dict[str, Any]],
        persona: Dict[str, Any],
        subtle_hint: Optional[str]
    ) -> Optional[str]:
        
        persona_name = persona.get("name", "Default")
        persona_examples_str = self._format_persona_examples(persona.get("examples", []))
        past_conversations_str = self._format_past_conversations(similar_messages)
        hint_str = subtle_hint if subtle_hint else "None."

        prompt = PROMPT_TEMPLATE.format(
            persona_name=persona_name,
            persona_examples=persona_examples_str,
            subtle_hint=hint_str,
            emotion=emotion,
            past_conversations=past_conversations_str,
            user_message=user_message
        )
        
        try:
            print("\n--- Sending Final Prompt to Gemini ---")
            response = self.model.generate_content(prompt, safety_settings=safety_settings)
            
            if response.prompt_feedback.block_reason:
                return f"Error: Input was blocked ({response.prompt_feedback.block_reason.name})."

            if not response.parts:
                finish_reason = response.candidates[0].finish_reason.name if response.candidates else "UNKNOWN"
                if finish_reason == "SAFETY":
                     return "Error: The AI's response was blocked by safety filters."
                else:
                     return f"Error: The AI returned an empty response (Reason: {finish_reason})."

            return response.text.strip()
            
        except Exception:
            traceback.print_exc()
            return "Sorry, a fatal error occurred while contacting the AI."

