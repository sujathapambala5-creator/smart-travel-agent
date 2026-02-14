# Sojourn - AI Travel Planner

A Stateful AI Agent that plans travel itineraries. Built with **LangGraph**, **FastAPI**, and **Vanilla JS**.

## 🚀 How to Run

### 1. Prerequisites
- Python 3.10+ installed.
- **API Keys** (Essential for Level 2):
    - OpenAI API Key
    - Tavily API Key
    - Add them to the `.env` file (rename `.env.example` if needed).

### 2. Install Backend
Open a terminal in this folder:
```bash
cd backend
pip install -r ../requirements.txt
```

### 3. Start the Server (The Brain)
```bash
uvicorn server:app --reload
```
*You should see a message saying "Application startup complete".*

### 4. Start the Frontend (The Interface)
1.  Open your browser.
2.  Go to `http://127.0.0.1:8000/`

## 🧠 Project Structure

- **`backend/`**:
    - `graph.py`: The Logic. Defines the Agents (Nodes) and Flow (Edges).
    - `state.py`: The Memory. Defines the data structure (City, Date, Budget).
    - `tools.py`: The Skills. Mock implementations of Weather/Search APIs.
    - `server.py`: The Web Server. Connects the Graph to the Internet.
- **`frontend/`**:
    - `index.html`: The Layout.
    - `style.css`: The Look (Dark Mode, Glassmorphism).
    - `script.js`: The Behavior (Talks to server.py).

## 🛠️ Customization
To use Real APIs (OpenAI / Tavily):
1.  Edit `backend/tools.py` to use `TavilySearchResults`.
2.  Edit `backend/graph.py` to use `ChatOpenAI`.
