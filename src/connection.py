import asyncio
from fastapi import FastAPI, WebSocket
from src.brain import MateBrain

app = FastAPI()
brain = MateBrain()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            # Receive prompt from the UI or an external script
            data = await websocket.receive_text()
            
            # Send 'thinking' state to UI
            await websocket.send_json({"type": "state", "value": "thinking"})
            
            full_response = ""
            # Stream the brain's response back word-by-word
            async for chunk in brain.get_response_stream(data):
                full_response += chunk
                await websocket.send_json({
                    "type": "text", 
                    "value": chunk
                })
            
            # Signal that the character is done talking
            await websocket.send_json({"type": "state", "value": "idle"})
            
    except Exception as e:
        print(f"Connection closed: {e}")