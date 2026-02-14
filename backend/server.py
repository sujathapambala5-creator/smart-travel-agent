from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional, Dict
import uvicorn
import uuid
import os

# Import our Graph application
# Note: We are in the same directory now
from graph import app as agent_app

app = FastAPI(title="Travel Agent API")

# Allow Frontend to talk to Backend (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For dev only. In prod, specify the frontend URL.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Data Models ---

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"

class ChatResponse(BaseModel):
    response: str
    itinerary: Optional[str] = None
    next_step: str

# --- In-Memory Session Store ---
# In a real app, use a database (Redis/Postgres)
# { "session_id": { "messages": [...], "preferences": ... } }
sessions: Dict[str, Dict] = {}

def get_or_create_session(session_id: str):
    if session_id not in sessions:
        sessions[session_id] = {
            "messages": [],
            "preferences": {},
            "search_results": [],
            "itinerary": None,
            "next_step": "start"
        }
    return sessions[session_id]

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest):
    print(f"Received message from {req.session_id}: {req.message}")
    
    # 1. Retrieve State
    state = get_or_create_session(req.session_id)
    
    # 2. Append User Message
    state["messages"].append(req.message)
    
    # 3. Run Graph
    # We invoke the agent with the current state
    try:
        new_state = agent_app.invoke(state)
        # Update our session store with the new state from the agent
        sessions[req.session_id] = new_state
        state = new_state
    except Exception as e:
        print(f"Error executing graph: {e}")
        # Return error to UI to see what happened
        return ChatResponse(
            response=f"SYSTEM ERROR: {str(e)}",
            next_step="error"
        )

    # 4. Formulate Response for Frontend
    # The graph doesn't explicitly return a "Bot Message" string in our simple design,
    # it just updates state. We need to interpret the state to give feedback.
    
    bot_msg = ""
    itinerary = state.get("itinerary")
    next_step = state.get("next_step")
    prefs = state.get("preferences", {})

    if itinerary:
        bot_msg = "Here is your complete itinerary! Let me know if you want to change anything."
    elif next_step == "ask_user":
        # Dynamic Questioning Logic (Same as CLI)
        if not prefs.get("city"):
            bot_msg = "That sounds exciting! Where exactly are you planning to go? (e.g., Paris, Tokyo, Nashville)"
        elif not prefs.get("start_date"):
            bot_msg = "Great choice. When are you looking to travel? (e.g., June, Next Week, 2026-05-20)"
        elif not prefs.get("interests"):
            bot_msg = "Noted. What kind of activities do you enjoy? (e.g., Food, Museums, Hiking)"
        else:
            bot_msg = "Almost done. What is your budget level?"
    elif next_step == "done":
        bot_msg = "Plan created."
    else:
        bot_msg = "I'm working on that..."

    return ChatResponse(
        response=bot_msg,
        itinerary=itinerary,
        next_step=next_step or "unknown"
    )

@app.get("/health")
def health_check():
    return {"status": "ok"}

# Mount static files (CSS, JS)
# Get the path to the frontend directory (one level up from backend)
frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

# Serve index.html at root
@app.get("/")
async def read_root():
    index_path = os.path.join(frontend_dir, "index.html")
    return FileResponse(index_path)

if __name__ == "__main__":
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
