from langgraph.graph import StateGraph, END
from typing import Dict, TypedDict, List
import re
from state import TravelState, TravelPreferences
# Note: We still import the tools which are NOW powered by Tavily
from tools import get_weather, search_activities

# --- NODES (The Agents) ---

def conversation_node(state: TravelState):
    """
    Node 1: Handles User Interaction (Manual Logic)
    """
    messages = state.get('messages', [])
    if not messages:
        return {"next_step": "ask_user"}
    
    last_user_msg = messages[-1].lower()
    print(f"\n[Conversation Node] Processing: '{last_user_msg}'")

    # Current preferences
    # We use setdefault to ensure keys exist even if state passed an empty dict
    prefs = state.get('preferences', {})
    prefs.setdefault("city", None)
    prefs.setdefault("start_date", None)
    prefs.setdefault("end_date", None)
    prefs.setdefault("interests", [])
    prefs.setdefault("budget", None)

    # --- MANUAL MATCHING LOGIC (Hybrid Mode) ---
    # Since we don't have a Brain (LLM), we look for specific words.
    
    # --- IMPROVED EXTRACTION LOGIC ---
    
    # 1. Generic Extraction (e.g., "trip to Tirumala", "visit Paris")
    # This helps support cities NOT in our hardcoded list.
    generic_match = re.search(r'(?:to|visit|into|at|in|toward)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)', last_user_msg.title())
    if generic_match:
        extracted_city = generic_match.group(1)
        # Avoid common false positives
        if extracted_city not in ["The", "My", "This", "Next"]:
            prefs['city'] = extracted_city
            print(f"   [Extraction] Generic Match Found: {extracted_city}")

    # 2. Strict Keyword Matching (Fallback)
    def match_city(keyword, city_name):
        # \b ensures we match the whole word, not inside another word (e.g., 'la' in 'tirumala')
        if re.search(r'\b' + re.escape(keyword) + r'\b', last_user_msg):
            prefs['city'] = city_name
            return True
        return False

    match_city("paris", "Paris")
    match_city("tokyo", "Tokyo")
    match_city("london", "London")
    if "new york" in last_user_msg or match_city("nyc", "New York"): prefs['city'] = "New York"
    if "india" in last_user_msg or match_city("delhi", "India") or match_city("mumbai", "India"): prefs['city'] = "India"
    match_city("rome", "Rome")
    match_city("italy", "Rome")
    match_city("barcelona", "Barcelona")
    match_city("spain", "Barcelona")
    match_city("dubai", "Dubai")
    match_city("uae", "Dubai")
    match_city("singapore", "Singapore")
    match_city("bali", "Bali")
    match_city("indonesia", "Bali")
    match_city("thailand", "Bangkok")
    match_city("bangkok", "Bangkok")
    match_city("amsterdam", "Amsterdam")
    match_city("netherlands", "Amsterdam")
    match_city("sydney", "Sydney")
    match_city("australia", "Sydney")
    if "los angeles" in last_user_msg or match_city("la", "Los Angeles"): prefs['city'] = "Los Angeles"
    if "san francisco" in last_user_msg or match_city("sf", "San Francisco"): prefs['city'] = "San Francisco"
    match_city("miami", "Miami")
    match_city("florida", "Miami")
    if "vegas" in last_user_msg or "las vegas" in last_user_msg: prefs['city'] = "Las Vegas"
    match_city("mexico", "Mexico")
    match_city("cancun", "Mexico")
    match_city("brazil", "Rio de Janeiro")
    match_city("rio", "Rio de Janeiro")
    match_city("greece", "Greece")
    match_city("athens", "Greece")
    match_city("santorini", "Greece")
    match_city("egypt", "Egypt")
    match_city("cairo", "Egypt")
    match_city("turkey", "Istanbul")
    match_city("istanbul", "Istanbul")
    match_city("vietnam", "Vietnam")
    match_city("hanoi", "Vietnam")
    match_city("korea", "Seoul")
    match_city("seoul", "Seoul")
    if "china" in last_user_msg or "beijing" in last_user_msg or "shanghai" in last_user_msg: prefs['city'] = "China"
    if "hong kong" in last_user_msg: prefs['city'] = "Hong Kong"
    match_city("maldives", "Maldives")
    match_city("switzerland", "Switzerland")
    match_city("zurich", "Switzerland")
    match_city("norway", "Norway")
    match_city("oslo", "Norway")
    match_city("iceland", "Iceland")
    match_city("reykjavik", "Iceland")
    if "canada" in last_user_msg or "toronto" in last_user_msg or "vancouver" in last_user_msg: prefs['city'] = "Canada"
    match_city("morocco", "Morocco")
    match_city("marrakech", "Morocco")
    if "south africa" in last_user_msg or "cape town" in last_user_msg: prefs['city'] = "South Africa"
    match_city("peru", "Peru")
    match_city("machu picchu", "Peru")
    match_city("argentina", "Argentina")
    match_city("buenos aires", "Argentina")
    if "usa" in last_user_msg or "united states" in last_user_msg or "america" in last_user_msg: prefs['city'] = "United States"
    if match_city("nashville", "Nashville") or match_city("tennessee", "Nashville") or match_city("franklin", "Nashville"): prefs['city'] = "Nashville"
    match_city("tirumala", "Tirumala")
    match_city("tirupati", "Tirupati")
    match_city("tirupathi", "Tirupati")
    # Dates
    if "june" in last_user_msg: 
        prefs['start_date'] = "June 10"
        prefs['end_date'] = "June 15"
    if "may" in last_user_msg: 
        prefs['start_date'] = "May 20"
        prefs['end_date'] = "May 25"
    if "january" in last_user_msg or "jan" in last_user_msg:
        prefs['start_date'] = "January 15"
        prefs['end_date'] = "January 20"
    if "february" in last_user_msg or "feb" in last_user_msg:
        prefs['start_date'] = "February 10"
        prefs['end_date'] = "February 15"
    if "march" in last_user_msg or "mar" in last_user_msg:
        prefs['start_date'] = "March 15"
        prefs['end_date'] = "March 20"
    if "april" in last_user_msg or "apr" in last_user_msg:
        prefs['start_date'] = "April 10"
        prefs['end_date'] = "April 15"
    if "july" in last_user_msg or "jul" in last_user_msg:
        prefs['start_date'] = "July 15"
        prefs['end_date'] = "July 20"
    if "august" in last_user_msg or "aug" in last_user_msg:
        prefs['start_date'] = "August 10"
        prefs['end_date'] = "August 15"
    if "september" in last_user_msg or "sept" in last_user_msg or "sep" in last_user_msg:
        prefs['start_date'] = "September 15"
        prefs['end_date'] = "September 20"
    if "october" in last_user_msg or "oct" in last_user_msg:
        prefs['start_date'] = "October 10"
        prefs['end_date'] = "October 15"
    if "november" in last_user_msg or "nov" in last_user_msg:
        prefs['start_date'] = "November 15"
        prefs['end_date'] = "November 20"
    if "december" in last_user_msg or "dec" in last_user_msg:
        prefs['start_date'] = "December 10"
        prefs['end_date'] = "December 15"
    if "next week" in last_user_msg or "this week" in last_user_msg:
        prefs['start_date'] = "Next Week"
        prefs['end_date'] = "Next Week"
    if "next month" in last_user_msg:
        prefs['start_date'] = "Next Month"
        prefs['end_date'] = "Next Month"
    if "summer" in last_user_msg:
        prefs['start_date'] = "July 1"
        prefs['end_date'] = "July 7"
    if "winter" in last_user_msg:
        prefs['start_date'] = "December 20"
        prefs['end_date'] = "December 27"
    if "spring" in last_user_msg:
        prefs['start_date'] = "April 1"
        prefs['end_date'] = "April 7"
    if "fall" in last_user_msg or "autumn" in last_user_msg:
        prefs['start_date'] = "October 1"
        prefs['end_date'] = "October 7"
        
    # REGEX Date Matching (YYYY-MM-DD)
    date_match = re.search(r'(\d{4}-\d{2}-\d{2})', last_user_msg)
    if date_match:
        prefs['start_date'] = date_match.group(1)
        prefs['end_date'] = "Flexible"
        
    # Interests
    def match_interest(keyword, interest_name):
        if re.search(r'\b' + re.escape(keyword) + r'\b', last_user_msg) and interest_name not in prefs['interests']:
            prefs['interests'].append(interest_name)
            return True
        return False

    match_interest("art", "art")
    match_interest("food", "food")
    match_interest("coffee", "coffee")
    match_interest("museum", "museums")
    match_interest("beach", "beaches")
    match_interest("hik", "hiking")
    match_interest("hiking", "hiking")
    match_interest("shop", "shopping")
    match_interest("shopping", "shopping")
    match_interest("nightlife", "nightlife")
    match_interest("party", "nightlife")
    match_interest("adventure", "adventure")
    match_interest("culture", "culture")
    match_interest("history", "culture")
    match_interest("nature", "nature")
    match_interest("wildlife", "nature")
    match_interest("relax", "relaxation")
    match_interest("spa", "relaxation")
    match_interest("temple", "temples")
    match_interest("religious", "temples")
    match_interest("spiritual", "temples")
    match_interest("photo", "photography")
    match_interest("photography", "photography")
    match_interest("sport", "sports")
    match_interest("sporting", "sports")
    match_interest("wine", "wine & dining")
    match_interest("drink", "wine & dining")
    match_interest("zoo", "zoo")
    match_interest("park", "parks")
    match_interest("historical", "historical places")
    match_interest("attractions", "attractions")
    match_interest("attraction", "attractions")
        
    # V2: Accommodation & Transport Extraction
    if "rent" in last_user_msg or "room" in last_user_msg or "stay" in last_user_msg:
        if "single" in last_user_msg: prefs['budget'] = "Economy (Single Room)"
        elif "double" in last_user_msg: prefs['budget'] = "Comfort (Double Room)"
        else: prefs['budget'] = "Standard"
        
    if "ride" in last_user_msg or "taxi" in last_user_msg or "cab" in last_user_msg or "transport" in last_user_msg:
        if "transportation" not in prefs['interests']:
            prefs['interests'].append("transportation")

    if "$" in last_user_msg or "budget" in last_user_msg:
        prefs['budget'] = "Premium/Luxury"

    # --- DECISION LOGIC ---
    # Check if we have all required information
    has_city = prefs.get('city') is not None
    has_dates = prefs.get('start_date') is not None
    has_interests = prefs.get('interests') and len(prefs['interests']) > 0
    
    print(f"   [Decision] City: {has_city}, Dates: {has_dates}, Interests: {has_interests}")
    print(f"   [Prefs] {prefs}")
    
    if has_city and has_dates and has_interests:
        print("   -> Sufficient info. Moving to Search.")
        return {"preferences": prefs, "next_step": "search"}
    else:
        print("   -> Missing info. Asking user for more.")
        return {"preferences": prefs, "next_step": "ask_user"}


def search_node(state: TravelState):
    """
    Node 2: Enricher (REAL TAVILY SEARCH)
    Responsibility: Use tools to check REAL weather and events.
    """
    print("\n[Search Node] Fetching real-time global data...")
    prefs = state['preferences']
    results = []

    # Safety checks - make sure we have all required data
    if not prefs.get('city'):
        print("   [ERROR] No city specified!")
        results.append("Error: Please specify a destination first.")
        return {"search_results": results, "next_step": "ask_user"}
    
    if not prefs.get('start_date'):
        print("   [ERROR] No start date specified!")
        results.append("Error: Please specify travel dates first.")
        return {"search_results": results, "next_step": "ask_user"}
    
    if not prefs.get('interests') or len(prefs['interests']) == 0:
        print("   [ERROR] No interests specified!")
        results.append("Error: Please tell me what activities you're interested in.")
        return {"search_results": results, "next_step": "ask_user"}

    try:
        # 1. Get Weather (Real)
        # We explicitly call the tool function
        weather = get_weather.invoke({"city": prefs['city'], "date": prefs['start_date']})
        results.append(f"Weather Forecast: {weather}")

        # 2. Get Activities (Real)
        for interest in prefs['interests']:
            activity_data = search_activities.invoke({"city": prefs['city'], "interest": interest})
            results.append(f"Top {interest} spots: {activity_data}")
            
    except Exception as e:
        print(f"Search Error: {e}")
        results.append("Could not fetch live data. (Check API Key)")

    return {"search_results": results, "next_step": "plan"}


def planner_node(state: TravelState):
    """
    Node 3: Planner (Manual Template)
    Responsibility: Synthesize everything into a final itinerary.
    """
    print("\n[Planner Node] Assembling itinerary...")
    prefs = state['preferences']
    results = state['search_results']
    
    # Simple Template join
    activities_text = "\n".join(results)
    
    # Dynamic Day-by-Day Logic
    # We take the raw search results and distribute them.
    # Result 0 is usually Weather.
    # Result 1..N are activities.
    
    weather_info = results[0] if len(results) > 0 else "Check Forecast"
    activity_1 = results[1] if len(results) > 1 else "Explore the City Center"
    activity_2 = results[2] if len(results) > 2 else "Visit a local Museum"
    activity_3 = results[3] if len(results) > 3 else "Enjoy local cuisine"
    activity_4 = results[4] if len(results) > 4 else "Discover hidden gems"
    activity_5 = results[5] if len(results) > 5 else "Relax and unwind"
    
    day_by_day_sections = f"""
## 📅 Day 1: Arrival & First Impressions
*   **Morning**: Arrive in {prefs['city']}. Check into your hotel.
*   **Afternoon**: *{activity_1}*.
*   **Evening**: Settlement and Light Dinner.

## 📅 Day 2: The Deep Dive
*   **Morning**: Breakfast at a local favorite.
*   **Daytime Activity**: *{activity_2}*.
*   **Evening**: Night walk or local entertainment.

## 📅 Day 3: Cultural Immersion
*   **Morning**: *{activity_3}*.
*   **Afternoon**: Exploration of nearby districts.
*   **Dinner**: Try a new cuisine.

## 📅 Day 4: Adventure & Nature
*   **Daytime**: *{activity_4}*.
*   **Late Afternoon**: Coffee break or shopping.
*   **Evening**: Prepare for your final full day/departure.

## 📅 Day 5: Memories & Departure
*   **Morning**: *{activity_5}*.
*   **Afternoon**: Pack your bags, buy souvenirs, and head to the airport/station.
"""
    
    accommodation_html = f"""
## 🏨 Stay Details ({prefs['budget'] if prefs['budget'] else 'Standard'})
*   **Recommendation**: Hand-picked local stays matching your preference.
*   **Estimated Cost**: $150 - $450 per night (Single/Double options).
*   **Facilities**: High-speed Wi-Fi, Breakfast, and central access.
"""
    
    transport_html = """
## 🚗 Local Transportation
*   **Rides & Taxis**: Available 24/7. Estimated $15-$30 for city trips.
*   **Public Transit**: Recommended for authentic local experiences.
""" if "transportation" in prefs['interests'] else ""

    offers_html = f"""
## 🎁 Exclusive TravelMate Offers
*   **Early Bird**: 15% off local museum tickets.
*   **Dining**: Buy 1 Get 1 at partner restaurants in {prefs['city']}.
"""

    checklist_html = """
## 🎒 TravelMate Premium Checklist
*   [ ] Travel insurance documents.
*   [ ] Local SIM or Roaming plan.
*   [ ] Power adapter & portable charger.
*   [ ] Weather-appropriate attire.
"""

    final_plan = f"""
# ✈️  PREMIUM TRIP TO {prefs['city'].upper()} (5-DAY PLAN)
**Assistant**: TravelMate
**Dates**: {prefs['start_date']} - {prefs['end_date']}
**Forecast**: {weather_info}

{accommodation_html}
{transport_html}
{offers_html}

{day_by_day_sections}

{checklist_html}

*   **Safe Travels!**
    """
    
    return {"itinerary": final_plan, "next_step": "done"}

# --- EDGES (The Wiring) ---

def route_step(state: TravelState):
    step = state['next_step']
    if step == "search":
        return "search_agent"
    elif step == "plan":
        return "planner_agent"
    elif step == "done":
        return END
    else:
        return END

# --- GRAPH CONSTRUCTION ---

workflow = StateGraph(TravelState)
workflow.add_node("conversation_agent", conversation_node)
workflow.add_node("search_agent", search_node)
workflow.add_node("planner_agent", planner_node)

workflow.set_entry_point("conversation_agent")

workflow.add_conditional_edges(
    "conversation_agent",
    route_step,
    {
        "search_agent": "search_agent",
        "planner_agent": "planner_agent",
        END: END
    }
)
workflow.add_edge("search_agent", "planner_agent")
workflow.add_edge("planner_agent", END)

app = workflow.compile()
