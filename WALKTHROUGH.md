# Full Stack Travel Agent Walkthrough

This document explains how your Frontend (The Face) talks to your Backend (The Brain).

## 1. The Big Picture
```mermaid
graph LR
    User[User in Browser] -- JSON Message --> API[FastAPI Server]
    API -- State Dict --> Graph[LangGraph Agent]
    Graph -- Nodes & Edges --> Tools[Weather/Search]
    Graph -- New State --> API
    API -- JSON Response --> User
```

## 2. The Frontend (Face)
**File: `script.js`**
This is where the user clicks "Send".

*   **Lines 46-53**: `fetch('http://127.0.0.1:8000/chat', ...)`
    *   This is the equivalent of "Calling" the backend.
    *   It packages the user's text into a JSON envelope: `{"message": "Paris", "session_id": "..."}`.
    *   It waits (`await`) for the server to reply.

## 3. The Backend (Brain Stem)
**File: `server.py`**
This is the bridge. It receives the envelope from the Frontend.

*   **Lines 47-66**: `async def chat_endpoint(req: ChatRequest)`
    *   **Line 51**: `get_or_create_session(req.session_id)` -> It looks up if we have talked to this user before. If yes, it retrieves their previous `State`.
    *   **Line 58**: `agent_app.invoke(state)` -> **CRITICAL STEP**. This passes control to LangGraph. The server pauses here and waits for the Agent to "think".

## 4. The Agent (The Brain)
**File: `backend/graph.py`**
Using the Mock Tools.

*   **Conversation Node**: "Oh, they said Paris." -> Updates State `city="Paris"`.
    *   Returns `next_step="search"`
*   **Edge Logic**: Sees `next_step="search"`, routes to `search_node`.
*   **Search Node**: Calls `get_weather("Paris")`. -> Updates State `search_results`.
    *   Returns `next_step="plan"`
*   **Planner Node**: Writes the itinerary. -> Updates State `itinerary`.
*   **Graph Finished**: Returns the final `New State` back to `server.py`.

## 5. The Return Trip
*   **`server.py`** (Lines 77-104):
    *   It looks at the `New State`.
    *   Did the agent create an itinerary? -> Send it back to frontend.
    *   Did the agent ask a question? -> Send that back.
*   **`script.js`** (Lines 57-67):
    *   It unlocks the "Thinking..." bubble.
    *   It adds the bot's text to the chat.
    *   It uses `renderItinerary()` to draw the nice card on the right side.

## Key Concept: "Stateless API, Stateful Agent"
*   Notice `server.py` has a `sessions` dictionary.
*   The API call itself is just one moment in time.
*   But we *persist* the `TravelState` between calls so the bot remembers "Paris" when you send the next message "Cheapest food there?".
