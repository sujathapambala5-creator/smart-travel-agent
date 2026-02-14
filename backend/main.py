from graph import app

def main():
    print("Welcome to the Smart Travel Agent! (Type 'quit' to exit)")
    print("I can help plan your trip. Where do you want to go?")

    # Initial State
    state = {
        "messages": [],
        "preferences": {},
        "search_results": [],
        "itinerary": None,
        "next_step": "start"
    }

    while True:
        user_input = input("\nYou: ")
        if user_input.lower() in ["quit", "exit"]:
            break
        
        # Update state with new message
        state["messages"].append(user_input)

        # Run the Graph
        # We stream the output to see steps happen
        print("--- Agent Working ---")
        scan_result = app.invoke(state)
        
        # Update our local state with result from graph
        state = scan_result
        
        # Check output
        if state.get("itinerary"):
            print("\n" + "="*40)
            print(state["itinerary"])
            print("="*40)
            # Reset/Clear? Or End?
            break
        elif state.get("next_step") == "ask_user":
            # Determine what to ask based on missing info (Simple rule engine)
            prefs = state.get("preferences", {})
            if not prefs.get("city"):
                print("Bot: That sounds great! Which city serves as your destination?")
            elif not prefs.get("start_date"):
                print("Bot: When are you planning to go? (e.g., June 10)")
            elif not prefs.get("interests"):
                print("Bot: What do you like to do? (Art, Food, Adventure)")
            else:
                print("Bot: Can you confirm your budget?")
        
if __name__ == "__main__":
    main()
