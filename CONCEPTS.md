# Understanding the Travel Agent Architecture
*A Beginner's Guide to LangGraph, RAG, and Agents*

Since you are new to this, let's break down the jargon into simple terms using your Travel Planner project as the example.

## Core Concepts

### 1. What is an Agent?
Think of an **Agent** as a smart worker. Unlike a simple script that always does A then B, an Agent can look at the situation and decide what to do next.
*   *In your project*: The "Planner Engine" is an agent. It "thinks": "Do I have the weather? No? Okay, I'll call the weather tool first."

### 2. What is RAG (Retrieval-Augmented Generation)?
LLMs (Large Language Models) like GPT-4 know a lot, but they don't know the future info (next week's weather) or specific details (current price of a café).
*   **Retrieval**: Go fetch missing info (Search Google, Call Weather API, Read a PDF).
*   **Augmented**: Attach that new info to the user's question.
*   **Generation**: Ask the LLM to answer using that attached info.
*   *In your project*: When the user says "Paris", the bot doesn't guess. It *searches* (Retrieves) "Things to do in Paris" and uses that to *write* (Generate) the plan.

### 3. What is LangGraph?
LangGraph is a library to build **Stateful Multi-Agent Applications**. It models your program as a **Graph** (like a flowchart).

#### The Components of LangGraph:

*   **State (The Shared Memory)**
    *   Imagine a clipboard passed around a room of workers.
    *   The **State** is that clipboard. It holds the "Destination", "Budget", "Dates", and "Chat History".
    *   *Code-wise*: It's just a Python Dictionary (TypedDict) that everyone can read and write to.

*   **Nodes (The Workers)**
    *   Each step in your flowchart is a **Node**.
    *   One node might be "Ask User Questions". Another might be "Search Google". Another might be "Write Itinerary".
    *   A Node takes the State (Clipboard), does work, and updates the State.

*   **Edges (The Roads)**
    *   Edges connect Nodes. They say "After Node A is done, go to Node B".
    *   **Conditional Edges**: These are decision points. "If we have the city, go to Search. If we don't, go back to Ask User."

## How It All Connects (Your Travel Bot)

Here is exactly how we will build your request:

1.  **State**: We define a `TravelState` that holds:
    ```python
    class TravelState(TypedDict):
        messages: list    # The chat conversation
        city: str         # "Paris"
        days: int         # 5
        weather: str      # "Sunny"
        itinerary: str    # Final output
    ```

2.  **Nodes**:
    *   `Node 1: UserInput`: Reads user message, extracts City/Dates. Updates `city` in State.
    *   `Node 2: Enricher (RAG)`: Sees `city` is "Paris". Calls Weather API. Calls Search API. Updates `weather` in State.
    *   `Node 3: Planner`: Reads `weather` and `city`. Writes a full itinerary. Updates `itinerary` in State.

3.  **Edges**:
    *   Start -> UserInput
    *   UserInput -> (Check: Do we have all info?) -> Yes: Enricher / No: End (Wait for more input)
    *   Enricher -> Planner
    *   Planner -> End

## "Agentic RAG"
This just means the "Retrieval" part is handled by an Agent. Instead of always searching for "Weather", the Agent decides *what* to search for based on the conversation.
*   *Example*: If you say "I like Art", the Agent decides to search for "Art Museums in Paris" instead of generic tourist spots.

---

We will build this step-by-step. I will create the files and explain each line.
