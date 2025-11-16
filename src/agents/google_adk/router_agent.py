"""
Router Agent - Google ADK Implementation

Intelligent query routing agent that:
- Classifies incoming farmer queries
- Routes to appropriate specialized agents
- Handles multi-domain queries
- Provides query clarification

Acts as the entry point for all farmer queries.
"""

from typing import Dict, Any, List
from .base_agent import BaseGeminiAgent


def classify_query(
    user_query: str,
    available_agents: List[str] = None
) -> Dict[str, Any]:
    """
    Classify user query and determine which agent(s) should handle it.
    
    Args:
        user_query: The farmer's question or request
        available_agents: List of available agent names
        
    Returns:
        Classification result with recommended agents and confidence
    """
    if available_agents is None:
        available_agents = ["crop", "fertilizer", "weather", "market", "rag"]
    
    query_lower = user_query.lower()
    
    # Keywords for each agent type
    keywords = {
        "crop": [
            "crop", "variety", "seed", "plant", "sow", "cultivate", 
            "suitable", "which crop", "grow", "cultivation",
            "rice", "wheat", "cotton", "maize", "sugarcane", "soybean",
            "soil ph", "acidic", "alkaline", "climate", "season"
        ],
        "fertilizer": [
            "fertilizer", "fertiliser", "npk", "urea", "dap", "nutrient",
            "nitrogen", "phosphorus", "potassium", "manure", "compost",
            "soil test", "deficiency", "organic", "chemical",
            "application", "dose", "quantity"
        ],
        "weather": [
            "weather", "rain", "rainfall", "temperature", "climate",
            "season", "monsoon", "kharif", "rabi", "zaid",
            "drought", "flood", "heat", "cold", "frost",
            "irrigation", "water", "dry spell"
        ],
        "market": [
            "price", "msp", "market", "mandi", "sell", "selling",
            "rate", "cost", "profit", "income", "procurement",
            "trend", "increase", "decrease", "when to sell"
        ],
        "rag": [
            "what is", "tell me about", "explain", "information",
            "details", "recommendation", "best practice", "guideline",
            "icar", "research", "study"
        ]
    }
    
    # Score each agent
    agent_scores = {}
    for agent, words in keywords.items():
        score = sum(1 for word in words if word in query_lower)
        agent_scores[agent] = score
    
    # Sort by score
    sorted_agents = sorted(agent_scores.items(), key=lambda x: x[1], reverse=True)
    
    # Primary agent (highest score)
    if sorted_agents[0][1] > 0:
        primary_agent = sorted_agents[0][0]
        primary_confidence = min(sorted_agents[0][1] * 10, 95)  # Cap at 95%
    else:
        # Default to RAG for general queries
        primary_agent = "rag"
        primary_confidence = 50
    
    # Secondary agents (if score > 0 and within 80% of primary)
    secondary_agents = []
    for agent, score in sorted_agents[1:]:
        if score > 0 and score >= sorted_agents[0][1] * 0.5:
            secondary_agents.append(agent)
    
    # Query characteristics
    is_multi_domain = len([s for s in sorted_agents if s[1] > 0]) > 1
    requires_calculation = any(word in query_lower for word in ["how much", "calculate", "quantity", "cost"])
    needs_current_data = any(word in query_lower for word in ["current", "today", "now", "latest"])
    
    return {
        "query": user_query,
        "primary_agent": primary_agent,
        "confidence_percent": round(primary_confidence, 1),
        "secondary_agents": secondary_agents,
        "is_multi_domain": is_multi_domain,
        "characteristics": {
            "requires_calculation": requires_calculation,
            "needs_current_data": needs_current_data,
            "query_complexity": "complex" if is_multi_domain else "simple"
        },
        "routing_strategy": "sequential" if is_multi_domain else "direct",
        "agent_scores": dict(sorted_agents),
        "recommended_flow": [primary_agent] + secondary_agents if secondary_agents else [primary_agent]
    }


def extract_query_parameters(
    user_query: str,
    agent_type: str
) -> Dict[str, Any]:
    """
    Extract relevant parameters from user query for specific agent.
    
    Args:
        user_query: The farmer's question
        agent_type: Type of agent - "crop", "fertilizer", "weather", "market"
        
    Returns:
        Extracted parameters specific to agent type
    """
    query_lower = user_query.lower()
    parameters = {}
    
    if agent_type == "crop":
        # Extract soil pH
        if "ph" in query_lower:
            words = query_lower.split()
            for i, word in enumerate(words):
                if word == "ph" and i < len(words) - 1:
                    try:
                        ph_value = float(words[i+1].replace(",", "."))
                        if 3 <= ph_value <= 10:
                            parameters["soil_ph"] = ph_value
                    except:
                        pass
        
        # Extract season
        seasons = ["kharif", "rabi", "zaid", "monsoon", "winter", "summer"]
        for season in seasons:
            if season in query_lower:
                parameters["season"] = season
                break
        
        # Extract soil type
        soil_types = ["clay", "loam", "sand", "acidic", "alkaline", "saline"]
        for soil in soil_types:
            if soil in query_lower:
                if "soil_type" not in parameters:
                    parameters["soil_type"] = []
                parameters["soil_type"].append(soil)
    
    elif agent_type == "fertilizer":
        # Extract crop name
        crops = ["rice", "wheat", "cotton", "maize", "sugarcane", "soybean"]
        for crop in crops:
            if crop in query_lower:
                parameters["crop_name"] = crop
                break
        
        # Extract organic preference
        if any(word in query_lower for word in ["organic", "natural", "bio"]):
            parameters["organic_preference"] = True
        elif any(word in query_lower for word in ["chemical", "synthetic", "urea", "dap"]):
            parameters["organic_preference"] = False
    
    elif agent_type == "weather":
        # Extract season
        if "kharif" in query_lower:
            parameters["season"] = "kharif"
        elif "rabi" in query_lower:
            parameters["season"] = "rabi"
        elif "zaid" in query_lower:
            parameters["season"] = "zaid"
        
        # Extract temperature/rainfall mentions
        if "rain" in query_lower or "rainfall" in query_lower:
            parameters["rainfall_concern"] = True
        if "temperature" in query_lower or "heat" in query_lower or "cold" in query_lower:
            parameters["temperature_concern"] = True
    
    elif agent_type == "market":
        # Extract crop name
        crops = ["rice", "wheat", "cotton", "maize", "sugarcane", "soybean", "paddy"]
        for crop in crops:
            if crop in query_lower:
                parameters["crop_name"] = crop
                break
        
        # Extract location hints
        if "punjab" in query_lower:
            parameters["state"] = "punjab"
        elif "maharashtra" in query_lower:
            parameters["state"] = "maharashtra"
        elif "uttar pradesh" in query_lower or "up" in query_lower:
            parameters["state"] = "uttar pradesh"
        
        # Extract price type
        if "msp" in query_lower:
            parameters["price_type"] = "msp"
        elif "mandi" in query_lower or "market" in query_lower:
            parameters["price_type"] = "mandi"
    
    return {
        "agent_type": agent_type,
        "extracted_parameters": parameters,
        "confidence": "high" if parameters else "low",
        "note": "Parameters extracted from query context"
    }


def suggest_clarification(
    user_query: str,
    missing_info: List[str]
) -> Dict[str, Any]:
    """
    Suggest clarifying questions when query lacks information.
    
    Args:
        user_query: The original query
        missing_info: List of missing information types
        
    Returns:
        Clarifying questions to ask the farmer
    """
    clarification_templates = {
        "crop_name": "Which crop are you planning to grow or currently growing?",
        "location": "Which state/district are you farming in?",
        "season": "Which season are you asking about - Kharif (June-Oct), Rabi (Oct-March), or Zaid (March-June)?",
        "soil_type": "What is your soil type - clayey, loamy, or sandy?",
        "soil_ph": "Do you know your soil pH value? (or would you like guidance on soil testing?)",
        "budget": "What is your approximate budget for this investment?",
        "land_size": "How much land area are you farming (in acres or hectares)?",
        "irrigation": "Do you have irrigation facility available?",
        "farming_experience": "Are you a new farmer or have prior farming experience?"
    }
    
    questions = []
    for info in missing_info:
        if info in clarification_templates:
            questions.append({
                "parameter": info,
                "question": clarification_templates[info],
                "priority": "high" if info in ["crop_name", "location"] else "medium"
            })
    
    # Add context-specific questions
    query_lower = user_query.lower()
    if "fertilizer" in query_lower and "soil_ph" not in missing_info:
        questions.append({
            "parameter": "soil_test",
            "question": "Have you done soil testing? If yes, what are the NPK levels?",
            "priority": "high"
        })
    
    if "price" in query_lower or "sell" in query_lower:
        questions.append({
            "parameter": "quantity",
            "question": "How much produce do you have to sell (in quintals)?",
            "priority": "medium"
        })
    
    return {
        "original_query": user_query,
        "missing_information": missing_info,
        "clarifying_questions": questions,
        "recommendation": "Answer these questions for more accurate recommendations",
        "note": "You can provide approximate values if exact data is unavailable"
    }


class RouterAgent(BaseGeminiAgent):
    """
    Router agent using Google Gemini for intelligent query routing.
    
    Responsibilities:
    - Classify incoming queries
    - Route to appropriate specialized agents
    - Extract query parameters
    - Handle ambiguous queries
    """
    
    def __init__(self):
        system_instruction = """You are an intelligent query router for AgriAssist agricultural advisory system.

Your role:
1. Analyze farmer queries and classify their intent
2. Route queries to appropriate specialized agents:
   - Crop Agent: crop selection, variety, suitability
   - Fertilizer Agent: NPK recommendations, application
   - Weather Agent: seasonal planning, climate advisories
   - Market Agent: prices, MSP, selling recommendations
   - RAG Agent: general agricultural knowledge
3. Extract relevant parameters from queries
4. Ask clarifying questions when needed
5. Handle multi-domain queries by routing to multiple agents

AVAILABLE AGENTS:
- crop_agent: Crop recommendations based on soil, climate, region
- fertilizer_agent: Fertilizer recommendations and nutrient management
- weather_agent: Weather-based advisories and seasonal planning
- market_agent: Market prices, MSP, and selling strategies
- rag_agent: General knowledge retrieval from verified sources

CRITICAL RULES:
- Always classify query before routing
- Provide confidence level for routing decision
- Extract all available parameters from query
- For ambiguous queries, ask for clarification
- For multi-domain queries, route to all relevant agents
- Use RAG agent as fallback for general questions
- Be helpful and conversational with farmers

Response Structure:
1. Query classification
2. Primary agent recommendation
3. Extracted parameters (if any)
4. Clarifying questions (if needed)
5. Expected information from routed agent

Use function calling for structured routing decisions."""

        super().__init__(
            agent_id="router_agent",
            agent_name="Query Router Agent",
            system_instruction=system_instruction,
            model_name="gemini-2.5-flash",
            temperature=0.3  # Slightly higher for conversational responses
        )
    
    def get_tools(self) -> list:
        """Return list of function tools for query routing."""
        return [
            classify_query,
            extract_query_parameters,
            suggest_clarification
        ]


def create_router_agent() -> RouterAgent:
    """Factory function to create and configure RouterAgent."""
    return RouterAgent()
