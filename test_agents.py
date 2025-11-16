"""
Test script for all AgriAssist agents.

Tests each agent individually before orchestration.
"""

import sys
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def test_fertilizer_agent():
    """Test Fertilizer Agent."""
    console.print(Panel("Testing Fertilizer Agent", style="bold green"))
    
    from src.agents.google_adk.fertilizer_agent import create_fertilizer_agent
    
    agent = create_fertilizer_agent()
    
    # Test query
    query = "I want to grow rice. My soil test shows 40 kg/ha nitrogen, 20 kg/ha phosphorus, and 15 kg/ha potassium. What fertilizer should I use?"
    
    console.print(f"\n[cyan]Query:[/cyan] {query}\n")
    
    result = agent.execute(query)
    console.print("[green]Response:[/green]")
    console.print(result.get("output", result))
    console.print("\n" + "="*80 + "\n")


def test_weather_agent():
    """Test Weather Agent."""
    console.print(Panel("Testing Weather Agent", style="bold blue"))
    
    from src.agents.google_adk.weather_agent import create_weather_agent
    
    agent = create_weather_agent()
    
    # Test query
    query = "What crops should I plan for the Kharif season? What are the key activities?"
    
    console.print(f"\n[cyan]Query:[/cyan] {query}\n")
    
    result = agent.execute(query)
    console.print("[green]Response:[/green]")
    console.print(result.get("output", result))
    console.print("\n" + "="*80 + "\n")


def test_market_agent():
    """Test Market Agent."""
    console.print(Panel("Testing Market Agent", style="bold yellow"))
    
    from src.agents.google_adk.market_agent import create_market_agent
    
    agent = create_market_agent()
    
    # Test query
    query = "What is the current MSP for wheat? Should I sell now or wait?"
    
    console.print(f"\n[cyan]Query:[/cyan] {query}\n")
    
    result = agent.execute(query)
    console.print("[green]Response:[/green]")
    console.print(result.get("output", result))
    console.print("\n" + "="*80 + "\n")


def test_router_agent():
    """Test Router Agent."""
    console.print(Panel("Testing Router Agent", style="bold magenta"))
    
    from src.agents.google_adk.router_agent import create_router_agent
    
    agent = create_router_agent()
    
    # Test queries
    queries = [
        "Which crop grows well in acidic soil?",
        "What is the MSP for cotton?",
        "How much urea should I apply to rice?",
        "What are the Kharif season crops?"
    ]
    
    for query in queries:
        console.print(f"\n[cyan]Query:[/cyan] {query}")
        
        result = agent.execute(f"Classify this query: {query}")
        console.print(f"[green]Routing:[/green] {result.get('output', result)[:200]}...\n")
    
    console.print("\n" + "="*80 + "\n")


def test_all_agents():
    """Test all agents."""
    console.print(Panel.fit(
        "🌾 AgriAssist - Complete Agent Testing Suite",
        style="bold white on green"
    ))
    
    try:
        # Test each agent
        test_fertilizer_agent()
        test_weather_agent()
        test_market_agent()
        test_router_agent()
        
        console.print(Panel.fit(
            "✅ All agents tested successfully!",
            style="bold green"
        ))
        
    except Exception as e:
        console.print(f"[red]❌ Error during testing: {e}[/red]")
        import traceback
        traceback.print_exc()


def create_agent_summary_table():
    """Create a summary table of all agents."""
    table = Table(title="AgriAssist Agent Summary", show_header=True, header_style="bold magenta")
    
    table.add_column("Agent", style="cyan", width=20)
    table.add_column("Purpose", style="green", width=40)
    table.add_column("Key Functions", style="yellow", width=30)
    
    agents = [
        ("Router Agent", "Query classification and routing", "classify_query, extract_parameters"),
        ("Crop Agent", "Crop recommendations", "analyze_soil, check_climate, get_regional_crops"),
        ("Fertilizer Agent", "Fertilizer recommendations", "get_fertilizer_rec, check_compatibility, calc_cost"),
        ("Weather Agent", "Weather advisories", "seasonal_advisory, rainfall_analysis, weather_alerts"),
        ("Market Agent", "Market intelligence", "get_msp, get_mandi_price, analyze_price_trend"),
        ("RAG Agent", "Knowledge retrieval", "query_with_sources, semantic_search")
    ]
    
    for agent_name, purpose, functions in agents:
        table.add_row(agent_name, purpose, functions)
    
    console.print("\n")
    console.print(table)
    console.print("\n")


if __name__ == "__main__":
    # Show summary
    create_agent_summary_table()
    
    # Ask user
    console.print("[yellow]Run complete agent tests? (y/n):[/yellow] ", end="")
    choice = input().strip().lower()
    
    if choice == 'y':
        test_all_agents()
    else:
        console.print("Test skipped. Run with 'y' to test all agents.")
