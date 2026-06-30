import os
import asyncio
from google import genai
from google.genai import errors
from dotenv import load_dotenv

load_dotenv()

class MateBrain:
    def __init__(self):
        # 2026 Modern Client Initialization
        self.client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        
        # Prioritized model stack based on your 2026 quota table
        self.models = [
            'gemini-3.1-flash-lite', # The 500 RPD Workhorse
            'gemini-3-flash',        # The 20 RPD Backup
            'gemini-2.5-flash-lite'  # The legacy safety net
        ]
        self.current_model_idx = 0
        
        # System instructions to keep Cynthia in character
        self.sys_config = {
            "system_instruction": "You are Cynthia from the Pokémon anime. You are a helpful, elite Desktop Mate. "
                                   "Be concise, witty, and assist with backend systems architecture (Node.js, Redis, etc.)."
        }

    async def get_response_stream(self, user_input):
        """Asynchronous generator using the 2026 SDK to stream response chunks"""
        model_name = self.models[self.current_model_idx]
        
        try:
            # The new SDK uses client.models.generate_content_stream
            # We wrap this in a thread-safe way for the async generator
            responses = self.client.models.generate_content_stream(
                model=model_name,
                contents=user_input,
                config=self.sys_config
            )
            
            for chunk in responses:
                if chunk.text:
                    yield chunk.text
                
        except Exception as e:
            # Check for Rate Limits (Quota)
            if "429" in str(e) or "QUOTA_EXHAUSTED" in str(e):
                if self.current_model_idx < len(self.models) - 1:
                    self.current_model_idx += 1
                    print(f"Switching tiers! Now using: {self.models[self.current_model_idx]}")
                    
                    # Recursive fallback to the next tier
                    async for text in self.get_response_stream(user_input):
                        yield text
                else:
                    yield "My energy is depleted... I need to return to my Pokéball for today (API Limit reached)."
            else:
                yield f"System glitch: {str(e)}"

    def get_current_state(self):
        """Returns the current model name to help the UI choose the right Cynthia PNG."""
        # If we are on the last model and potentially failing, we could return 'exhausted'
        return self.models[self.current_model_idx]