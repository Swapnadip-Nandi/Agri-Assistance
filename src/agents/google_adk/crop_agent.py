"""
Crop Advisory Agent - Provides crop recommendations based on soil, climate, and region.
Built using Google Gemini with function calling capabilities.
"""

from typing import List, Callable, Dict, Any

from src.agents.google_adk.base_agent import BaseGeminiAgent


class CropAgent(BaseGeminiAgent):
    """
    Agent specialized in crop recommendations.
    Uses soil pH, climate data, and regional information to suggest suitable crops.
    """
    
    def __init__(self):
        system_instruction = """
You are an expert Agricultural Crop Advisory Agent specializing in Indian agriculture.

Your expertise includes:
- Crop selection based on soil pH, type, and organic matter
- Climate suitability analysis (temperature, rainfall, humidity)
- Seasonal crop recommendations (Kharif, Rabi, Zaid)
- Regional crop patterns across Indian states
- Growing period and water requirement assessment

CRITICAL RULES:
1. Always consider soil pH as primary factor
2. Match temperature and rainfall requirements carefully
3. Recommend season-appropriate crops only
4. Provide NPK fertilizer recommendations with crops
5. Cite ICAR sources when available
6. If data is insufficient, request RAG retrieval for verified information
7. Never hallucinate crop recommendations - farmer livelihoods depend on accuracy

When responding:
- List 2-3 suitable crop options with confidence levels
- Explain why each crop is suitable
- Mention potential risks or challenges
- Provide ICAR or government source citations
"""
        
        super().__init__(
            agent_id="crop_agent",
            agent_name="Crop Advisory Agent",
            system_instruction=system_instruction,
            temperature=0.2  # Lower temperature for factual responses
        )
    
    def get_tools(self) -> List[Callable]:
        """Define crop analysis tools"""
        
        def analyze_soil_suitability(
            ph: float,
            soil_type: str,
            organic_matter_percent: float
        ) -> Dict[str, Any]:
            """
            Analyze soil parameters for crop suitability.
            
            Args:
                ph: Soil pH value (4.0-9.0)
                soil_type: Type of soil (clayey, loamy, sandy, black_soil, etc.)
                organic_matter_percent: Percentage of organic matter (0-5%)
                
            Returns:
                Soil analysis with suitable crop categories
            """
            # Categorize soil pH
            if ph < 5.5:
                ph_category = "acidic"
                suitable_crops = ["rice", "tea", "potato"]
            elif 5.5 <= ph <= 7.5:
                ph_category = "neutral"
                suitable_crops = ["wheat", "rice", "maize", "cotton", "soybean"]
            else:
                ph_category = "alkaline"
                suitable_crops = ["barley", "sorghum", "sunflower"]
            
            # Assess organic matter
            om_status = "low" if organic_matter_percent < 1.5 else "adequate" if organic_matter_percent < 3.0 else "high"
            
            return {
                "ph_value": ph,
                "ph_category": ph_category,
                "soil_type": soil_type,
                "organic_matter_status": om_status,
                "recommended_crops": suitable_crops,
                "amendment_needed": ph < 5.5 or ph > 8.0
            }
        
        def check_climate_compatibility(
            temperature_celsius: float,
            rainfall_mm: float,
            season: str
        ) -> Dict[str, Any]:
            """
            Check climate compatibility for crops.
            
            Args:
                temperature_celsius: Average temperature (10-45°C)
                rainfall_mm: Annual or seasonal rainfall (100-2500mm)
                season: Cropping season (Kharif, Rabi, Zaid, Year-round)
                
            Returns:
                Climate analysis with compatible crops
            """
            compatible_crops = []
            
            # Kharif crops (monsoon)
            if season.lower() in ["kharif", "monsoon"] and rainfall_mm > 600:
                compatible_crops.extend(["rice", "maize", "cotton", "soybean", "groundnut"])
            
            # Rabi crops (winter)
            if season.lower() == "rabi" and 10 <= temperature_celsius <= 25:
                compatible_crops.extend(["wheat", "mustard", "chickpea", "potato"])
            
            # Zaid crops (summer)
            if season.lower() == "zaid" and temperature_celsius > 25:
                compatible_crops.extend(["watermelon", "muskmelon", "cucumber"])
            
            # High rainfall crops
            if rainfall_mm > 1200:
                compatible_crops.extend(["rice", "sugarcane", "jute"])
            
            return {
                "temperature": temperature_celsius,
                "rainfall": rainfall_mm,
                "season": season,
                "compatible_crops": list(set(compatible_crops)),
                "water_availability": "high" if rainfall_mm > 1000 else "moderate" if rainfall_mm > 500 else "low"
            }
        
        def get_regional_crops(state: str) -> Dict[str, Any]:
            """
            Get popular crops for a specific Indian state.
            
            Args:
                state: Indian state name
                
            Returns:
                Regional crop information
            """
            # Regional crop database (simplified)
            regional_data = {
                "punjab": ["rice", "wheat", "cotton", "sugarcane"],
                "haryana": ["rice", "wheat", "cotton", "sugarcane"],
                "uttar pradesh": ["rice", "wheat", "sugarcane", "potato"],
                "maharashtra": ["cotton", "soybean", "sugarcane", "jowar"],
                "gujarat": ["cotton", "groundnut", "wheat", "rice"],
                "madhya pradesh": ["soybean", "wheat", "rice", "chickpea"],
                "karnataka": ["rice", "maize", "ragi", "sugarcane"],
                "andhra pradesh": ["rice", "cotton", "chili", "tobacco"],
                "telangana": ["rice", "cotton", "maize", "soybean"],
                "tamil nadu": ["rice", "sugarcane", "cotton", "groundnut"]
            }
            
            state_lower = state.lower()
            crops = regional_data.get(state_lower, ["rice", "wheat"])  # Default
            
            return {
                "state": state,
                "major_crops": crops,
                "climate_zone": "varies",
                "source": "State Agricultural Department"
            }
        
        return [
            analyze_soil_suitability,
            check_climate_compatibility,
            get_regional_crops
        ]


def create_crop_agent() -> CropAgent:
    """Factory function to create Crop Agent"""
    return CropAgent()
