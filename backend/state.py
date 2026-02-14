from typing import TypedDict, List, Optional

class TravelPreferences(TypedDict):
    """Stores the specific details extracted from user input."""
    city: Optional[str]
    start_date: Optional[str]
    end_date: Optional[str]
    interests: List[str]
    budget: Optional[str]

class TravelState(TypedDict):
    """
    The Master State of the Graph.
    This dict is passed between every node.
    """
    messages: List[str]            # Simple history of strings (User: ..., Bot: ...)
    preferences: TravelPreferences  # Extraction data
    search_results: List[str]      # Web search info
    accommodation_info: Optional[str] # V2: Hotel/Rent details
    transport_info: Optional[str]     # V2: Cab/Ride details
    itinerary: Optional[str]        # Final plan
    next_step: str                 # Control flag
