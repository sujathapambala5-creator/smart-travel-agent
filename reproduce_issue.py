
import sys
import os

# Ensure backend acts as root for imports
sys.path.append(os.path.abspath("backend"))

from backend.graph import app as agent_app
from backend.state import TravelState

def test_interaction():
    # Initial state
    state = {
        "messages": ["I like museums"], # This triggers 'if "museum" in last_user_msg...' which accesses prefs['interests']
        "preferences": {}, # Empty prefs to trigger the bug
        "search_results": [],
        "itinerary": None,
        "next_step": "start"
    }

    print("--- Invoking Graph ---")
    new_state = agent_app.invoke(state)
    print("--- New State ---")
    print(new_state)
    
    prefs = new_state.get("preferences", {})
    next_step = new_state.get("next_step")
    
    print(f"\nPrefs City: {prefs.get('city')}")
    print(f"Next Step: {next_step}")

    bot_msg = ""
    if next_step == "ask_user":
        if not prefs.get("city"):
            bot_msg = "That sounds exciting! Where exactly are you planning to go?"
        elif not prefs.get("start_date"):
            bot_msg = "Great choice. When are you looking to travel?"
        elif not prefs.get("interests"):
            bot_msg = "Noted. What kind of activities do you enjoy? (e.g., Food, Museums, Hiking)"
        else:
            bot_msg = "Almost done. What is your budget level?"
            
    print(f"\nCalculated Bot Message: '{bot_msg}'")

if __name__ == "__main__":
    test_interaction()
