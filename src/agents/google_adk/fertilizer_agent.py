"""
Fertilizer Agent - Google ADK Implementation

Provides fertilizer recommendations based on:
- Crop nutrient requirements (NPK)
- Soil test results and deficiencies
- Organic vs inorganic preferences
- Application timing and methods

Uses function calling for structured recommendations.
"""

from typing import Dict, Any, List
from .base_agent import BaseGeminiAgent


def get_fertilizer_recommendation(
    crop_name: str,
    soil_nitrogen: float,
    soil_phosphorus: float,
    soil_potassium: float,
    organic_preference: bool = False
) -> Dict[str, Any]:
    """
    Get fertilizer recommendation based on crop and soil nutrient levels.
    
    Args:
        crop_name: Name of the crop (e.g., "rice", "wheat", "cotton")
        soil_nitrogen: Available nitrogen in soil (kg/ha)
        soil_phosphorus: Available phosphorus in soil (kg/ha)
        soil_potassium: Available potassium in soil (kg/ha)
        organic_preference: Whether to prefer organic fertilizers
        
    Returns:
        Dictionary with fertilizer recommendations and application schedule
    """
    # Crop NPK requirements (kg/ha) - ICAR recommended
    crop_requirements = {
        "rice": {"N": 120, "P": 60, "K": 40},
        "wheat": {"N": 120, "P": 60, "K": 40},
        "maize": {"N": 120, "P": 60, "K": 40},
        "cotton": {"N": 120, "P": 60, "K": 60},
        "sugarcane": {"N": 250, "P": 80, "K": 80},
        "soybean": {"N": 30, "P": 80, "K": 40},  # Lower N due to nitrogen fixation
    }
    
    crop = crop_name.lower()
    if crop not in crop_requirements:
        return {
            "error": f"Crop '{crop_name}' not found in database",
            "available_crops": list(crop_requirements.keys())
        }
    
    required = crop_requirements[crop]
    
    # Calculate deficit
    n_deficit = max(0, required["N"] - soil_nitrogen)
    p_deficit = max(0, required["P"] - soil_phosphorus)
    k_deficit = max(0, required["K"] - soil_potassium)
    
    recommendations = []
    
    if organic_preference:
        # Organic fertilizer recommendations
        if n_deficit > 0:
            fym_needed = n_deficit * 200  # ~0.5% N in FYM
            recommendations.append({
                "fertilizer": "Farmyard Manure (FYM)",
                "quantity_kg_per_ha": round(fym_needed),
                "nutrient_supplied": {"N": round(fym_needed * 0.005), "P": round(fym_needed * 0.0025), "K": round(fym_needed * 0.005)},
                "application_time": "15-20 days before sowing",
                "method": "Broadcast and incorporate into soil"
            })
        
        if n_deficit > 60 or p_deficit > 30:
            recommendations.append({
                "fertilizer": "Vermicompost",
                "quantity_kg_per_ha": 2000,
                "nutrient_supplied": {"N": 20, "P": 10, "K": 20},
                "application_time": "At sowing",
                "method": "Apply in rows or broadcast"
            })
        
        if k_deficit > 20:
            recommendations.append({
                "fertilizer": "Wood Ash",
                "quantity_kg_per_ha": 500,
                "nutrient_supplied": {"K": 25},
                "application_time": "Before flowering",
                "method": "Top dressing"
            })
    else:
        # Inorganic fertilizer recommendations
        if n_deficit > 0:
            urea_needed = n_deficit / 0.46  # 46% N in Urea
            recommendations.append({
                "fertilizer": "Urea (46% N)",
                "quantity_kg_per_ha": round(urea_needed),
                "nutrient_supplied": {"N": round(urea_needed * 0.46)},
                "application_time": "Split: 1/2 at sowing, 1/4 at tillering, 1/4 at panicle initiation",
                "method": "Side dressing or broadcasting"
            })
        
        if p_deficit > 0:
            dap_needed = p_deficit / 0.46  # 46% P2O5 in DAP
            recommendations.append({
                "fertilizer": "DAP (18% N, 46% P2O5)",
                "quantity_kg_per_ha": round(dap_needed),
                "nutrient_supplied": {"N": round(dap_needed * 0.18), "P": round(dap_needed * 0.46)},
                "application_time": "Full dose at sowing",
                "method": "Drill placement or broadcasting"
            })
        
        if k_deficit > 0:
            mop_needed = k_deficit / 0.60  # 60% K2O in MOP
            recommendations.append({
                "fertilizer": "Muriate of Potash (MOP) (60% K2O)",
                "quantity_kg_per_ha": round(mop_needed),
                "nutrient_supplied": {"K": round(mop_needed * 0.60)},
                "application_time": "Full dose at sowing",
                "method": "Broadcasting and incorporation"
            })
        
        # Micronutrient recommendation if needed
        if crop in ["rice", "wheat"]:
            recommendations.append({
                "fertilizer": "Zinc Sulphate (21% Zn)",
                "quantity_kg_per_ha": 25,
                "nutrient_supplied": {"Zn": 5.25},
                "application_time": "At sowing (first crop) or every 2-3 years",
                "method": "Soil application or foliar spray (0.5% solution)"
            })
    
    return {
        "crop": crop_name,
        "soil_nutrients": {
            "nitrogen_kg_per_ha": soil_nitrogen,
            "phosphorus_kg_per_ha": soil_phosphorus,
            "potassium_kg_per_ha": soil_potassium
        },
        "required_nutrients": required,
        "deficit": {
            "nitrogen_kg_per_ha": n_deficit,
            "phosphorus_kg_per_ha": p_deficit,
            "potassium_kg_per_ha": k_deficit
        },
        "recommendations": recommendations,
        "total_cost_estimate_inr": len(recommendations) * 2000,  # Rough estimate
        "source": "ICAR Fertilizer Recommendations",
        "note": "Adjust based on detailed soil testing. Apply lime if pH < 5.5"
    }


def check_fertilizer_compatibility(
    fertilizer_list: List[str]
) -> Dict[str, Any]:
    """
    Check compatibility between different fertilizers for mixing.
    
    Args:
        fertilizer_list: List of fertilizer names to check compatibility
        
    Returns:
        Compatibility information and warnings
    """
    # Incompatibility matrix
    incompatible_pairs = {
        ("urea", "ammonium_sulfate"): "Can cause ammonia volatilization",
        ("urea", "single_super_phosphate"): "Reduces nitrogen efficiency",
        ("ammonium_sulfate", "lime"): "Causes ammonia loss",
        ("dap", "lime"): "Reduces phosphorus availability",
        ("zinc_sulfate", "lime"): "Forms insoluble zinc compounds",
        ("ammonium_chloride", "super_phosphate"): "Hygroscopic mixture"
    }
    
    fertilizers_normalized = [f.lower().replace(" ", "_").replace("-", "_") for f in fertilizer_list]
    
    warnings = []
    for i, fert1 in enumerate(fertilizers_normalized):
        for fert2 in fertilizers_normalized[i+1:]:
            pair = (fert1, fert2)
            reverse_pair = (fert2, fert1)
            
            if pair in incompatible_pairs:
                warnings.append({
                    "fertilizer_1": fertilizer_list[i],
                    "fertilizer_2": fertilizer_list[fertilizers_normalized.index(fert2)],
                    "issue": incompatible_pairs[pair],
                    "recommendation": "Apply separately with 7-10 days gap"
                })
            elif reverse_pair in incompatible_pairs:
                warnings.append({
                    "fertilizer_1": fertilizer_list[fertilizers_normalized.index(fert2)],
                    "fertilizer_2": fertilizer_list[i],
                    "issue": incompatible_pairs[reverse_pair],
                    "recommendation": "Apply separately with 7-10 days gap"
                })
    
    if warnings:
        return {
            "compatible": False,
            "warnings": warnings,
            "source": "ICAR Fertilizer Mixing Guidelines"
        }
    else:
        return {
            "compatible": True,
            "message": "These fertilizers can be mixed and applied together",
            "best_practice": "Mix just before application to prevent caking",
            "source": "ICAR Fertilizer Mixing Guidelines"
        }


def calculate_fertilizer_cost(
    fertilizer_type: str,
    quantity_kg: float,
    subsidy_applicable: bool = True
) -> Dict[str, Any]:
    """
    Calculate fertilizer cost with subsidy considerations.
    
    Args:
        fertilizer_type: Type of fertilizer (e.g., "urea", "dap", "mop")
        quantity_kg: Quantity in kilograms
        subsidy_applicable: Whether government subsidy is applicable
        
    Returns:
        Cost breakdown with subsidy information
    """
    # Approximate prices (INR per kg) - 2024 rates
    market_prices = {
        "urea": 6.5,
        "dap": 27.0,
        "mop": 17.0,
        "npk_complex": 24.0,
        "ssp": 8.0,
        "zinc_sulfate": 45.0,
        "vermicompost": 8.0,
        "fym": 2.0
    }
    
    # Subsidy percentages (approximate)
    subsidies = {
        "urea": 0.80,  # 80% subsidized
        "dap": 0.50,   # 50% subsidized
        "mop": 0.40,   # 40% subsidized
        "npk_complex": 0.45,
        "ssp": 0.30,
        "zinc_sulfate": 0.00,  # No subsidy
        "vermicompost": 0.00,
        "fym": 0.00
    }
    
    fert_key = fertilizer_type.lower().replace(" ", "_").replace("-", "_")
    
    if fert_key not in market_prices:
        return {
            "error": f"Fertilizer '{fertilizer_type}' not found",
            "available_fertilizers": list(market_prices.keys())
        }
    
    market_price_per_kg = market_prices[fert_key]
    total_market_price = market_price_per_kg * quantity_kg
    
    if subsidy_applicable and fert_key in subsidies:
        subsidy_rate = subsidies[fert_key]
        subsidy_amount = total_market_price * subsidy_rate
        farmer_pays = total_market_price - subsidy_amount
    else:
        subsidy_rate = 0.0
        subsidy_amount = 0.0
        farmer_pays = total_market_price
    
    return {
        "fertilizer": fertilizer_type,
        "quantity_kg": quantity_kg,
        "market_price_per_kg_inr": market_price_per_kg,
        "total_market_price_inr": round(total_market_price, 2),
        "subsidy_applicable": subsidy_applicable and subsidy_rate > 0,
        "subsidy_rate_percent": round(subsidy_rate * 100, 1),
        "subsidy_amount_inr": round(subsidy_amount, 2),
        "farmer_pays_inr": round(farmer_pays, 2),
        "note": "Prices vary by state and season. Check with local dealers.",
        "source": "Department of Fertilizers, Govt of India"
    }


class FertilizerAgent(BaseGeminiAgent):
    """
    Fertilizer recommendation agent using Google Gemini with function calling.
    
    Provides:
    - NPK-based fertilizer recommendations
    - Organic vs inorganic options
    - Compatibility checks
    - Cost calculations with subsidy
    """
    
    def __init__(self):
        system_instruction = """You are an expert fertilizer advisor for Indian farmers.

Your role:
1. Recommend appropriate fertilizers based on crop needs and soil test results
2. Provide both organic and inorganic fertilizer options
3. Check fertilizer compatibility for mixing
4. Calculate costs including government subsidies
5. Suggest application timing and methods

CRITICAL RULES:
- Base recommendations ONLY on soil test results provided
- Always cite ICAR (Indian Council of Agricultural Research) guidelines
- Provide NPK calculations clearly
- Warn about fertilizer incompatibilities
- Include application timing (basal, split doses)
- Consider farmer's budget and subsidy availability
- NEVER hallucinate fertilizer products or brands
- If uncertain, recommend soil testing first

Always structure your response with:
- Nutrient deficit analysis
- Fertilizer recommendations (type, quantity, timing)
- Cost breakdown
- Application method
- Safety precautions

Use function calling to provide accurate, data-backed recommendations."""

        super().__init__(
            agent_id="fertilizer_agent",
            agent_name="Fertilizer Recommendation Agent",
            system_instruction=system_instruction,
            model_name="gemini-2.5-flash",
            temperature=0.2  # Low temperature for precise calculations
        )
    
    def get_tools(self) -> list:
        """Return list of function tools for fertilizer recommendations."""
        return [
            get_fertilizer_recommendation,
            check_fertilizer_compatibility,
            calculate_fertilizer_cost
        ]


def create_fertilizer_agent() -> FertilizerAgent:
    """Factory function to create and configure FertilizerAgent."""
    return FertilizerAgent()
