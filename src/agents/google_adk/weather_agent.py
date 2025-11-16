"""
Weather Agent - Google ADK Implementation

Provides weather-based agricultural advisories:
- Seasonal planning (Kharif, Rabi, Zaid)
- Rainfall pattern analysis
- Temperature stress warnings
- Crop protection advisories

Uses function calling for structured weather recommendations.
"""

from typing import Dict, Any, List
from datetime import datetime
from .base_agent import BaseGeminiAgent


def get_seasonal_advisory(
    season: str,
    region: str = "general"
) -> Dict[str, Any]:
    """
    Get agricultural advisory for specific season.
    
    Args:
        season: Season name - "kharif", "rabi", or "zaid"
        region: Agricultural region (e.g., "punjab", "maharashtra", "general")
        
    Returns:
        Seasonal advisory with crop recommendations and practices
    """
    season = season.lower()
    
    seasonal_data = {
        "kharif": {
            "months": ["June", "July", "August", "September"],
            "season_type": "Monsoon (Southwest)",
            "typical_rainfall_mm": [600, 1200],
            "temperature_range_c": [25, 35],
            "major_crops": ["Rice", "Maize", "Cotton", "Soybean", "Sorghum", "Bajra"],
            "key_activities": [
                "Pre-monsoon ploughing and field preparation",
                "Seed treatment and selection",
                "Timely sowing with first monsoon showers",
                "Weed management during active growth",
                "Pest surveillance (stem borers, leaf folders)",
                "Disease monitoring (blast, blight)"
            ],
            "advisories": [
                "Monitor IMD rainfall forecasts for sowing time",
                "Ensure good drainage to prevent waterlogging",
                "Apply nitrogen fertilizer in splits to prevent leaching",
                "Be prepared for dry spells with life-saving irrigation",
                "Use mulching to conserve soil moisture"
            ],
            "risks": [
                "Delayed monsoon onset",
                "Mid-season dry spells (July-August)",
                "Excessive rainfall causing waterlogging",
                "High humidity leading to fungal diseases"
            ]
        },
        "rabi": {
            "months": ["October", "November", "December", "January", "February"],
            "season_type": "Winter (Post-monsoon)",
            "typical_rainfall_mm": [50, 200],
            "temperature_range_c": [10, 25],
            "major_crops": ["Wheat", "Barley", "Chickpea", "Mustard", "Peas", "Potato"],
            "key_activities": [
                "Field preparation after Kharif harvest",
                "Timely sowing (October-November)",
                "Irrigation scheduling (critical stages)",
                "Frost protection measures",
                "Nutrient management for winter crops",
                "Disease control (rust, aphids)"
            ],
            "advisories": [
                "Plan irrigation schedule - wheat needs 4-6 irrigations",
                "Apply farmyard manure before sowing",
                "Monitor for late-season heat stress (February-March)",
                "Protect crops from frost in northern regions",
                "Harvest at physiological maturity to prevent shattering"
            ],
            "risks": [
                "Frost damage in December-January (North India)",
                "Terminal heat stress in March",
                "Water scarcity in tail-end areas",
                "Hailstorms in February-March"
            ]
        },
        "zaid": {
            "months": ["March", "April", "May", "June"],
            "season_type": "Summer (Pre-monsoon)",
            "typical_rainfall_mm": [0, 100],
            "temperature_range_c": [30, 45],
            "major_crops": ["Watermelon", "Cucumber", "Bitter Gourd", "Moong Dal", "Fodder Crops"],
            "key_activities": [
                "Intensive irrigation planning",
                "Heat-tolerant variety selection",
                "Mulching for moisture conservation",
                "Frequent irrigation (2-3 days interval)",
                "Protection from heat stress",
                "Early morning harvesting"
            ],
            "advisories": [
                "Use drip irrigation to conserve water",
                "Apply organic mulch to reduce soil temperature",
                "Harvest early in morning to prevent wilting",
                "Monitor for water stress symptoms daily",
                "Consider short-duration varieties"
            ],
            "risks": [
                "Extreme heat stress (40°C+)",
                "Water scarcity and drought",
                "Rapid moisture loss from soil",
                "Pre-monsoon thunderstorms damaging crops",
                "High evapotranspiration rates"
            ]
        }
    }
    
    if season not in seasonal_data:
        return {
            "error": f"Season '{season}' not recognized",
            "available_seasons": ["kharif", "rabi", "zaid"],
            "note": "Please use one of the available seasons"
        }
    
    data = seasonal_data[season]
    
    return {
        "season": season.capitalize(),
        "region": region.capitalize(),
        "months": data["months"],
        "season_type": data["season_type"],
        "climate_conditions": {
            "typical_rainfall_mm": data["typical_rainfall_mm"],
            "temperature_range_c": data["temperature_range_c"]
        },
        "recommended_crops": data["major_crops"],
        "key_activities": data["key_activities"],
        "advisories": data["advisories"],
        "potential_risks": data["risks"],
        "source": "India Meteorological Department (IMD) & ICAR",
        "updated": datetime.now().strftime("%Y-%m-%d")
    }


def analyze_rainfall_pattern(
    monthly_rainfall_mm: List[float],
    crop_type: str = "kharif"
) -> Dict[str, Any]:
    """
    Analyze rainfall pattern and provide crop management advisory.
    
    Args:
        monthly_rainfall_mm: List of monthly rainfall values (mm)
        crop_type: Type of crop - "kharif", "rabi", or "zaid"
        
    Returns:
        Analysis of rainfall pattern with irrigation recommendations
    """
    if not monthly_rainfall_mm or len(monthly_rainfall_mm) == 0:
        return {"error": "Please provide monthly rainfall data"}
    
    total_rainfall = sum(monthly_rainfall_mm)
    avg_rainfall = total_rainfall / len(monthly_rainfall_mm)
    max_rainfall = max(monthly_rainfall_mm)
    min_rainfall = min(monthly_rainfall_mm)
    
    # Coefficient of variation
    import statistics
    if len(monthly_rainfall_mm) > 1:
        std_dev = statistics.stdev(monthly_rainfall_mm)
        cv = (std_dev / avg_rainfall * 100) if avg_rainfall > 0 else 0
    else:
        cv = 0
    
    # Rainfall adequacy assessment
    crop_requirements = {
        "kharif": {"min": 800, "optimal": 1000, "max": 2000},
        "rabi": {"min": 200, "optimal": 400, "max": 600},
        "zaid": {"min": 0, "optimal": 100, "max": 200}
    }
    
    req = crop_requirements.get(crop_type.lower(), crop_requirements["kharif"])
    
    if total_rainfall < req["min"]:
        adequacy = "Deficit"
        recommendation = "Supplemental irrigation required throughout season"
        risk_level = "High"
    elif total_rainfall < req["optimal"]:
        adequacy = "Below Normal"
        recommendation = "Plan for 2-3 protective irrigations during critical stages"
        risk_level = "Medium"
    elif total_rainfall <= req["max"]:
        adequacy = "Adequate"
        recommendation = "Rely on rainfall with 1-2 life-saving irrigations"
        risk_level = "Low"
    else:
        adequacy = "Excess"
        recommendation = "Ensure proper drainage, risk of waterlogging"
        risk_level = "Medium-High"
    
    # Distribution assessment
    if cv < 50:
        distribution = "Uniform - Well distributed rainfall"
    elif cv < 80:
        distribution = "Moderate - Some variability in rainfall"
    else:
        distribution = "Erratic - Highly variable rainfall pattern"
    
    # Identify dry spells (months with <50mm rain in kharif)
    dry_spell_threshold = 50 if crop_type.lower() == "kharif" else 20
    dry_months = [i+1 for i, rain in enumerate(monthly_rainfall_mm) if rain < dry_spell_threshold]
    
    advisories = []
    if dry_months:
        advisories.append(f"Dry spell expected in month(s): {', '.join(map(str, dry_months))}. Plan irrigation.")
    
    if max_rainfall > 300:
        advisories.append("Heavy rainfall periods detected. Ensure field drainage to prevent waterlogging.")
    
    if cv > 60:
        advisories.append("Erratic rainfall pattern. Consider water harvesting and conservation practices.")
    
    return {
        "crop_type": crop_type.capitalize(),
        "total_rainfall_mm": round(total_rainfall, 1),
        "average_monthly_mm": round(avg_rainfall, 1),
        "rainfall_range": {
            "minimum_mm": round(min_rainfall, 1),
            "maximum_mm": round(max_rainfall, 1)
        },
        "distribution": {
            "pattern": distribution,
            "coefficient_of_variation_percent": round(cv, 1)
        },
        "adequacy": adequacy,
        "risk_level": risk_level,
        "recommendation": recommendation,
        "advisories": advisories,
        "irrigation_planning": {
            "required": adequacy in ["Deficit", "Below Normal"],
            "estimated_irrigations": 3 if adequacy == "Deficit" else 1 if adequacy == "Below Normal" else 0
        },
        "source": "IMD Rainfall Analysis Guidelines"
    }


def get_weather_alert(
    temperature_c: float,
    humidity_percent: float,
    rainfall_expected: bool,
    crop_stage: str
) -> Dict[str, Any]:
    """
    Get weather-based alerts and protective measures for crops.
    
    Args:
        temperature_c: Current temperature in Celsius
        humidity_percent: Relative humidity percentage
        rainfall_expected: Whether rainfall is expected in next 48 hours
        crop_stage: Current crop stage - "vegetative", "flowering", "grain_filling", "maturity"
        
    Returns:
        Weather alerts and recommended protective actions
    """
    alerts = []
    actions = []
    severity = "Normal"
    
    # Temperature stress alerts
    if temperature_c > 40:
        alerts.append({
            "type": "Heat Stress",
            "severity": "High",
            "description": f"Temperature {temperature_c}°C is critically high",
            "impact": "Reduced photosynthesis, pollen sterility, accelerated maturity"
        })
        actions.append("Apply light irrigation to cool the crop canopy")
        actions.append("Consider foliar spray of 2% KCl solution in evening")
        severity = "High"
        
    elif temperature_c > 35:
        alerts.append({
            "type": "Heat Warning",
            "severity": "Medium",
            "description": f"Temperature {temperature_c}°C is above normal",
            "impact": "Increased water demand, potential yield reduction"
        })
        actions.append("Monitor soil moisture and irrigate if needed")
        severity = "Medium"
        
    elif temperature_c < 10:
        alerts.append({
            "type": "Cold Stress",
            "severity": "High",
            "description": f"Temperature {temperature_c}°C is critically low",
            "impact": "Frost damage, slowed growth, tissue damage"
        })
        actions.append("Consider frost protection measures (smoke, irrigation)")
        actions.append("Avoid irrigation during cold periods")
        severity = "High"
    
    # Humidity-based disease risk
    if humidity_percent > 85 and rainfall_expected:
        alerts.append({
            "type": "Disease Risk",
            "severity": "High",
            "description": f"High humidity ({humidity_percent}%) + rainfall = high disease pressure",
            "impact": "Favorable for fungal diseases (blast, blight, rust)"
        })
        actions.append("Apply preventive fungicide before rainfall")
        actions.append("Ensure good field drainage")
        actions.append("Scout for disease symptoms after rain")
        if severity == "Normal":
            severity = "High"
    
    elif humidity_percent > 75:
        alerts.append({
            "type": "Disease Watch",
            "severity": "Medium",
            "description": f"Moderate humidity ({humidity_percent}%)",
            "impact": "Moderate risk of foliar diseases"
        })
        actions.append("Monitor crop for disease symptoms")
        if severity == "Normal":
            severity = "Medium"
    
    # Crop stage specific advisories
    stage_advisories = {
        "vegetative": "Critical stage for vegetative growth. Ensure adequate nutrients and water.",
        "flowering": "Most sensitive stage. Avoid any stress (water, heat, cold).",
        "grain_filling": "Maintain soil moisture. High temperatures can reduce grain weight.",
        "maturity": "Avoid irrigation. Prepare for harvest."
    }
    
    if crop_stage.lower() in stage_advisories:
        actions.append(stage_advisories[crop_stage.lower()])
    
    if not alerts:
        alerts.append({
            "type": "Normal Conditions",
            "severity": "Low",
            "description": "Weather conditions are favorable",
            "impact": "No immediate risk to crops"
        })
        actions.append("Continue regular crop management practices")
    
    return {
        "weather_conditions": {
            "temperature_c": temperature_c,
            "humidity_percent": humidity_percent,
            "rainfall_expected": rainfall_expected,
            "crop_stage": crop_stage.capitalize()
        },
        "overall_severity": severity,
        "alerts": alerts,
        "recommended_actions": actions,
        "next_steps": [
            "Monitor weather updates from IMD",
            "Check crop regularly for stress symptoms",
            "Be prepared to take protective measures"
        ],
        "source": "IMD Weather Advisory System",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }


class WeatherAgent(BaseGeminiAgent):
    """
    Weather advisory agent using Google Gemini with function calling.
    
    Provides:
    - Seasonal agricultural advisories
    - Rainfall pattern analysis
    - Weather alerts for crop protection
    - Climate-based recommendations
    """
    
    def __init__(self):
        system_instruction = """You are an expert agro-meteorology advisor for Indian farmers.

Your role:
1. Provide seasonal crop planning advisories (Kharif, Rabi, Zaid)
2. Analyze rainfall patterns and irrigation needs
3. Issue weather-based alerts for crop protection
4. Recommend climate-appropriate practices

CRITICAL RULES:
- Base advisories on IMD (India Meteorological Department) data
- Consider Indian agricultural seasons: Kharif (June-Oct), Rabi (Oct-March), Zaid (March-June)
- Warn about climate risks: heat stress, frost, drought, excess rain
- Provide crop stage-specific weather advisories
- Include both preventive and responsive measures
- NEVER hallucinate weather forecasts - work with provided data only
- Reference regional weather patterns for India

Always structure your response with:
- Current weather assessment
- Risk level and alerts
- Recommended protective actions
- Crop stage considerations
- Timing for interventions

Use function calling for accurate weather-based recommendations."""

        super().__init__(
            agent_id="weather_agent",
            agent_name="Weather Advisory Agent",
            system_instruction=system_instruction,
            model_name="gemini-2.5-flash",
            temperature=0.2
        )
    
    def get_tools(self) -> list:
        """Return list of function tools for weather advisories."""
        return [
            get_seasonal_advisory,
            analyze_rainfall_pattern,
            get_weather_alert
        ]


def create_weather_agent() -> WeatherAgent:
    """Factory function to create and configure WeatherAgent."""
    return WeatherAgent()
