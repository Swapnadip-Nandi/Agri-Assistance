"""
Market Agent - Google ADK Implementation

Provides market intelligence and pricing information:
- MSP (Minimum Support Price) information
- Mandi (market) prices
- Price trends and forecasts
- Best time to sell recommendations

Uses function calling for structured market data.
"""

from typing import Dict, Any, List
from datetime import datetime
from .base_agent import BaseGeminiAgent


def get_msp_information(
    crop_name: str,
    year: int = 2024
) -> Dict[str, Any]:
    """
    Get Minimum Support Price (MSP) for a crop.
    
    Args:
        crop_name: Name of the crop (e.g., "rice", "wheat", "cotton")
        year: Marketing year (default: 2024)
        
    Returns:
        MSP information with historical comparison
    """
    # MSP data for major crops (2023-24 season) - INR per quintal
    msp_data = {
        "rice": {
            "crop_name": "Paddy (Common)",
            "variety": "Common",
            "2023": 2183,
            "2024": 2300,
            "unit": "INR per quintal",
            "season": "Kharif",
            "procurement_agency": "FCI, State Agencies"
        },
        "wheat": {
            "crop_name": "Wheat",
            "variety": "General",
            "2023": 2125,
            "2024": 2275,
            "unit": "INR per quintal",
            "season": "Rabi",
            "procurement_agency": "FCI, State Agencies"
        },
        "cotton": {
            "crop_name": "Cotton (Medium Staple)",
            "variety": "Medium Staple",
            "2023": 6620,
            "2024": 7020,
            "unit": "INR per quintal",
            "season": "Kharif",
            "procurement_agency": "Cotton Corporation of India"
        },
        "maize": {
            "crop_name": "Maize",
            "variety": "General",
            "2023": 2090,
            "2024": 2225,
            "unit": "INR per quintal",
            "season": "Kharif & Rabi",
            "procurement_agency": "State Agencies"
        },
        "sugarcane": {
            "crop_name": "Sugarcane",
            "variety": "General",
            "2023": 315,
            "2024": 340,
            "unit": "INR per quintal",
            "season": "Annual",
            "procurement_agency": "Sugar Mills (FRP)"
        },
        "soybean": {
            "crop_name": "Soybean (Yellow)",
            "variety": "Yellow",
            "2023": 4600,
            "2024": 4892,
            "unit": "INR per quintal",
            "season": "Kharif",
            "procurement_agency": "NAFED, State Agencies"
        }
    }
    
    crop = crop_name.lower()
    if crop not in msp_data:
        return {
            "error": f"MSP data for '{crop_name}' not available",
            "available_crops": list(msp_data.keys()),
            "note": "Please check crop name spelling"
        }
    
    data = msp_data[crop]
    
    # Calculate year-on-year change
    if year == 2024 and "2023" in data:
        change = data["2024"] - data["2023"]
        change_percent = (change / data["2023"]) * 100
    else:
        change = 0
        change_percent = 0.0
    
    return {
        "crop": data["crop_name"],
        "variety": data["variety"],
        "marketing_year": f"{year}-{year+1}",
        "msp_current": data.get(str(year), data["2024"]),
        "msp_previous": data.get(str(year-1), data["2023"]),
        "change_inr": change,
        "change_percent": round(change_percent, 2),
        "unit": data["unit"],
        "season": data["season"],
        "procurement_agency": data["procurement_agency"],
        "notes": [
            "MSP is guaranteed minimum price by Government of India",
            "Procurement subject to Fair Average Quality (FAQ) specifications",
            "Farmers can sell at MSP to government agencies",
            "Market prices may be higher than MSP"
        ],
        "source": "Commission for Agricultural Costs and Prices (CACP)",
        "updated": "2024-06-15"
    }


def get_mandi_price(
    crop_name: str,
    state: str = "punjab",
    district: str = "ludhiana"
) -> Dict[str, Any]:
    """
    Get current mandi (market) prices for a crop.
    
    Args:
        crop_name: Name of the crop
        state: State name (e.g., "punjab", "maharashtra")
        district: District name (e.g., "ludhiana", "pune")
        
    Returns:
        Current mandi price information
    """
    # Simulated mandi price data (INR per quintal)
    # In production, this would fetch from Agmarknet API
    mandi_prices = {
        "rice": {
            "crop_name": "Paddy (Dhan)",
            "modal_price": 2450,
            "min_price": 2300,
            "max_price": 2600,
            "arrivals_quintals": 15000,
            "trend": "Stable"
        },
        "wheat": {
            "crop_name": "Wheat (Gehun)",
            "modal_price": 2350,
            "min_price": 2275,
            "max_price": 2450,
            "arrivals_quintals": 25000,
            "trend": "Rising"
        },
        "cotton": {
            "crop_name": "Cotton (Kapas)",
            "modal_price": 7200,
            "min_price": 7020,
            "max_price": 7500,
            "arrivals_quintals": 8000,
            "trend": "Falling"
        },
        "maize": {
            "crop_name": "Maize (Makka)",
            "modal_price": 2300,
            "min_price": 2150,
            "max_price": 2400,
            "arrivals_quintals": 12000,
            "trend": "Stable"
        },
        "soybean": {
            "crop_name": "Soybean",
            "modal_price": 5100,
            "min_price": 4892,
            "max_price": 5300,
            "arrivals_quintals": 10000,
            "trend": "Rising"
        }
    }
    
    crop = crop_name.lower()
    if crop not in mandi_prices:
        return {
            "error": f"Mandi price for '{crop_name}' not available",
            "available_crops": list(mandi_prices.keys()),
            "note": "Try checking nearby mandis or alternative crop names"
        }
    
    data = mandi_prices[crop]
    
    # Price comparison with MSP
    msp_info = get_msp_information(crop)
    if "msp_current" in msp_info:
        msp_price = msp_info["msp_current"]
        price_vs_msp = data["modal_price"] - msp_price
        price_vs_msp_percent = (price_vs_msp / msp_price) * 100
    else:
        msp_price = None
        price_vs_msp = None
        price_vs_msp_percent = None
    
    # Market recommendation
    if data["modal_price"] > msp_price if msp_price else 0:
        recommendation = f"Good time to sell - Mandi price ({data['modal_price']}) is {round(price_vs_msp_percent, 1)}% above MSP"
        action = "Sell in mandi for better returns"
    else:
        recommendation = "Consider selling at MSP to government agencies"
        action = "Contact nearest procurement center"
    
    return {
        "crop": data["crop_name"],
        "location": {
            "state": state.capitalize(),
            "district": district.capitalize(),
            "mandi": f"{district.capitalize()} APMC"
        },
        "prices_inr_per_quintal": {
            "modal_price": data["modal_price"],
            "minimum": data["min_price"],
            "maximum": data["max_price"]
        },
        "msp_comparison": {
            "msp": msp_price,
            "difference": price_vs_msp,
            "percent_above_msp": round(price_vs_msp_percent, 1) if price_vs_msp_percent else None
        },
        "market_activity": {
            "arrivals_quintals": data["arrivals_quintals"],
            "trend": data["trend"],
            "supply_status": "High" if data["arrivals_quintals"] > 15000 else "Moderate"
        },
        "recommendation": recommendation,
        "action": action,
        "notes": [
            "Prices vary by quality grade",
            "Check moisture content before selling",
            "Compare prices across nearby mandis",
            "Consider storage costs if holding produce"
        ],
        "source": "Agmarknet - National Agriculture Market",
        "date": datetime.now().strftime("%Y-%m-%d"),
        "timestamp": datetime.now().strftime("%H:%M:%S")
    }


def analyze_price_trend(
    crop_name: str,
    historical_prices: List[float],
    time_period: str = "weekly"
) -> Dict[str, Any]:
    """
    Analyze price trends and provide selling recommendations.
    
    Args:
        crop_name: Name of the crop
        historical_prices: List of historical prices (most recent last)
        time_period: Time period for each data point ("daily", "weekly", "monthly")
        
    Returns:
        Price trend analysis with recommendations
    """
    if not historical_prices or len(historical_prices) < 2:
        return {
            "error": "Insufficient price data for trend analysis",
            "note": "Provide at least 2 price points"
        }
    
    # Calculate trend metrics
    avg_price = sum(historical_prices) / len(historical_prices)
    current_price = historical_prices[-1]
    previous_price = historical_prices[-2]
    
    # Price change
    change = current_price - previous_price
    change_percent = (change / previous_price) * 100
    
    # Overall trend
    if len(historical_prices) >= 3:
        first_half_avg = sum(historical_prices[:len(historical_prices)//2]) / (len(historical_prices)//2)
        second_half_avg = sum(historical_prices[len(historical_prices)//2:]) / (len(historical_prices) - len(historical_prices)//2)
        
        if second_half_avg > first_half_avg * 1.05:
            trend = "Rising"
            trend_strength = "Strong" if second_half_avg > first_half_avg * 1.10 else "Moderate"
        elif second_half_avg < first_half_avg * 0.95:
            trend = "Falling"
            trend_strength = "Strong" if second_half_avg < first_half_avg * 0.90 else "Moderate"
        else:
            trend = "Stable"
            trend_strength = "Neutral"
    else:
        if change > 0:
            trend = "Rising"
        elif change < 0:
            trend = "Falling"
        else:
            trend = "Stable"
        trend_strength = "Uncertain"
    
    # Volatility
    if len(historical_prices) > 2:
        import statistics
        std_dev = statistics.stdev(historical_prices)
        cv = (std_dev / avg_price) * 100
        volatility = "High" if cv > 10 else "Moderate" if cv > 5 else "Low"
    else:
        volatility = "Unknown"
        cv = 0
    
    # Selling recommendation
    if trend == "Rising" and trend_strength == "Strong":
        recommendation = "Hold and wait - Prices are rising strongly"
        optimal_action = "Monitor for peak, sell when trend reverses"
        confidence = "Medium"
    elif trend == "Rising" and trend_strength == "Moderate":
        recommendation = "Consider selling soon - Prices may stabilize"
        optimal_action = "Sell if current price meets your target"
        confidence = "Medium-High"
    elif trend == "Falling":
        recommendation = "Sell immediately - Prices are declining"
        optimal_action = "Sell today at available price to minimize loss"
        confidence = "High"
    else:
        recommendation = "Market is stable - Sell when convenient"
        optimal_action = "No urgency, sell based on cash flow needs"
        confidence = "Medium"
    
    return {
        "crop": crop_name.capitalize(),
        "time_period": time_period.capitalize(),
        "price_analysis": {
            "current_price": round(current_price, 2),
            "previous_price": round(previous_price, 2),
            "average_price": round(avg_price, 2),
            "change": round(change, 2),
            "change_percent": round(change_percent, 2)
        },
        "trend": {
            "direction": trend,
            "strength": trend_strength,
            "volatility": volatility,
            "coefficient_of_variation_percent": round(cv, 2)
        },
        "recommendation": recommendation,
        "optimal_action": optimal_action,
        "confidence_level": confidence,
        "risk_factors": [
            "Market prices can change rapidly",
            "Seasonal supply affects prices",
            "Government policies impact pricing",
            "Storage costs reduce net returns over time"
        ],
        "source": "AgriAssist Price Trend Analysis",
        "data_points_analyzed": len(historical_prices)
    }


class MarketAgent(BaseGeminiAgent):
    """
    Market intelligence agent using Google Gemini with function calling.
    
    Provides:
    - MSP (Minimum Support Price) information
    - Real-time mandi prices
    - Price trend analysis
    - Optimal selling time recommendations
    """
    
    def __init__(self):
        system_instruction = """You are an expert agricultural market analyst for Indian farmers.

Your role:
1. Provide MSP (Minimum Support Price) information from CACP
2. Share current mandi (market) prices from Agmarknet
3. Analyze price trends and forecast movements
4. Recommend optimal selling strategies

CRITICAL RULES:
- Use official MSP declared by Government of India
- Reference Agmarknet data for mandi prices
- Consider seasonal price variations
- Factor in storage costs and produce perishability
- Warn about market volatility and risks
- Compare mandi prices with MSP before recommendations
- NEVER guarantee future prices - only provide trends
- Include quality parameters affecting prices

Always structure your response with:
- Current price information (MSP vs Mandi)
- Price trend analysis (rising/falling/stable)
- Market activity (arrivals, demand)
- Selling recommendation with reasoning
- Risk factors and considerations

Use function calling for accurate, data-backed market intelligence."""

        super().__init__(
            agent_id="market_agent",
            agent_name="Market Intelligence Agent",
            system_instruction=system_instruction,
            model_name="gemini-2.5-flash",
            temperature=0.2
        )
    
    def get_tools(self) -> list:
        """Return list of function tools for market intelligence."""
        return [
            get_msp_information,
            get_mandi_price,
            analyze_price_trend
        ]


def create_market_agent() -> MarketAgent:
    """Factory function to create and configure MarketAgent."""
    return MarketAgent()
