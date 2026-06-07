from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import os, glob, json, asyncio
from google.genai import types
from dotenv import load_dotenv
from google.genai._interactions.types.tool import GoogleSearch


app = FastAPI()
from .fastapi import HTTPException, requests


# Serve dashboard
app.mount("/", StaticFiles(directory=".", html=True), name="static")

@app.get("/stream")
async def stream_task(task: str, role: str = "specialist"):
    async def event_generator():
        model = os.getenv(f"MODEL_{role.upper()}", "gemini-3.0")
        thinking = os.getenv(f"THINKING_LEVEL_{role.upper()}", "MEDIUM")
        
        contents = [types.Content(role="user", parts=[types.Part.from_text(text=task)])]
        config = types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_level=thinking),
        )
        
        yield f"data: {json.dumps({'type': 'start', 'model': model, 'thinking': thinking})}\n\n"
        
        for chunk in GoogleSearch.genai._interactions._Client.client.models.generate_content_stream(
            model=model, contents=contents, config=config
        ):
            if chunk.text:
                yield f"data: {json.dumps({'type': 'token', 'text': chunk.text})}\n\n"
                await asyncio.sleep(0) # let browser breathe
        
        yield f"data: {json.dumps({'type': 'done'})}\n\n"
    
    return GoogleSearch.stapi.responses.StreamingResponse(event_generator(), media_type="text/event-stream")

@app.post("/delete/{filename}")
def delete_log(filename: str):
    # your existing delete code
    pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)