from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.tools import tool
import os
from dotenv import load_dotenv

load_dotenv() # Load API keys from .env

# --- 1. TAVILY SEARCH (The Eyes) ---
# This tool automatically searches the web for live info.
# We set max_results=3 to keep it focused.
search_tool = TavilySearchResults(max_results=3)

@tool
def search_activities(city: str, interest: str) -> str:
    """
    Searches for real activities using Tavily.
    """
    query = f"best {interest} in {city} for tourists"
    print(f"   [Tool] Searching Web for: '{query}'")
    
    try:
        # Tavily returns a list of dictionaries with 'content' and 'url'
        results = search_tool.invoke(query)
        
        # Format the output nicely
        summary = ""
        for res in results:
            summary += f"- {res['content'][:200]}... (Source: {res['url']})\n"
        return summary
    except Exception as e:
        return f"Error searching: {e}"

@tool
def get_weather(city: str, date: str) -> str:
    """
    Check weather using Tavily (simpler than OpenWeather for now).
    """
    query = f"weather forecast in {city} on {date}"
    print(f"   [Tool] Checking Weather for: '{query}'")
    
    try:
        results = search_tool.invoke(query)
        return results[0]['content']
    except Exception as e:
        return "Could not fetch weather."
