import sys
import asyncio
import uvicorn
import os
from threading import Thread
from qasync import QEventLoop
from PyQt6.QtWidgets import QApplication
from src.interface import MateWindow
from src.brain import MateBrain

# Local imports - ensuring your project structure is respected
from src.interface import MateWindow
from src.brain import MateBrain




def run_server():
    """
    Runs the FastAPI backend (Nervous System) in a background thread.
    We set reload=False and log_level='error' for maximum stability.
    """
    try:
        # Port 8765 is used for your local sri-care backend services
        uvicorn.run("src.connection:app", port=8765, log_level="error", reload=False)
    except Exception as e:
        print(f"CRITICAL: Nervous System Server Error: {e}")

def main():
    """
    The heart of the application. Integrates the UI and the Brain via qasync.
    """
    # 2. Initialize the PyQt6 Application
    app = QApplication(sys.argv)
    
    # 3. Setup the Memory-Safe Async Event Loop
    # qasync allows us to run Python's asyncio alongside the Qt Event Loop
    loop = QEventLoop(app)
    asyncio.set_event_loop(loop)

    # 4. Create the Window Instance
    brain = MateBrain()
    mate = MateWindow()

    # 5. Define the Streaming Logic (Internal bridge)
    async def process_thought(text):
        """
        Handles the streaming response from Gemini 3.1. 
        Updates UI states (Thinking -> Idle) based on model performance.
        """ 
         # Change Cynthia to her Thinking pose (assets/cynthia_thinking.png)
        mate.set_state("thinking")
        # Open the chat header and prepare the stream
        mate.update_chat_view("<br><b style='color:#cc0000;'>Cynthia:</b> ")

        try:
            # Stream response chunks directly into the Big Chat Bubble
            async for chunk in brain.get_response_stream(text):
                if chunk:
                    mate.update_chat_view(chunk)
                    # This 'await' is the secret sauce: it lets the UI repaint
                    await asyncio.sleep(0.01) 
        except Exception as e:
            mate.update_chat_view(f"<br><i>Error: {e}</i>")
        except Exception as e:
            mate.update_chat_view(f"<br><i style='color:red;'>Connection lost: {str(e)}</i>")

        finally:
            # 3. Always return to the correct idle state
            current_tier = brain.get_current_state()
            mate.set_state(current_tier)    

        # Dynamically switch the idle image based on the model tier (e.g., Flash Lite)
        current_tier = brain.get_current_state()
        mate.set_state(current_tier)

    # 6. Interaction Callback
    def on_user_talk(text):
        """
        Triggered when you hit 'Send' in the Chat Overlay.
        Schedules the async thought process without freezing the UI.
        """
        print(f"Trainer Prompt Received: {text}")
        loop = asyncio.get_event_loop()
        loop.create_task(process_thought(text))

    # 7. Connect and Display
    mate.brain_callback = on_user_talk
    mate.show()

    # 8. Launch the FastAPI Thread (Daemon mode for OS-safe shutdown)
    # This ensures Cynthia stays connected to your sri-care backend
    server_thread = Thread(target=run_server, daemon=True)
    server_thread.start()

    # 9. Enter the managed loop
    # Replacing app.exec() with loop.run_forever() for async compatibility
    with loop:
        loop.run_forever()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        # Standard OS-safe exit for terminal interruptions (Ctrl+C)
        print("\nCynthia is returning to her Pokéball...")
        import os
        os._exit(0)