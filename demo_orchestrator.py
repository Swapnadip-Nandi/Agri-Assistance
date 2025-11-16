"""
AgriAssist Orchestrator Demo

Demonstrates the complete multi-agent system with LangGraph orchestration.
"""

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from src.orchestrator.langgraph_workflow import create_orchestrator

console = Console()


def demo_orchestrator():
    """Demonstrate the orchestrator with various queries."""
    
    console.print(Panel.fit(
        "🌾 AgriAssist Multi-Agent Orchestrator Demo",
        style="bold white on green"
    ))
    
    # Create orchestrator
    console.print("\n[yellow]Initializing orchestrator...[/yellow]")
    orchestrator = create_orchestrator(
        enable_translation=False,  # Set to True to test Hindi
        use_rag_for_verification=True
    )
    console.print("[green]✅ Orchestrator ready![/green]\n")
    
    # Test queries demonstrating different agent routing
    test_cases = [
        {
            "name": "Crop Selection Query",
            "query": "I have acidic soil with pH 5.2 in Punjab. Which crop should I plant during monsoon season?",
            "expected_agent": "crop_agent"
        },
        {
            "name": "Fertilizer Recommendation",
            "query": "What fertilizer should I apply for wheat cultivation? I need organic options.",
            "expected_agent": "fertilizer_agent"
        },
        {
            "name": "Market Intelligence",
            "query": "What is the current MSP for rice? Should I sell now or wait for better prices?",
            "expected_agent": "market_agent"
        },
        {
            "name": "Weather Advisory",
            "query": "What are the key farming activities for Rabi season? Any weather risks?",
            "expected_agent": "weather_agent"
        },
        {
            "name": "Multi-Domain Query",
            "query": "I want to grow cotton. Tell me about soil requirements, fertilizer needs, and current market prices.",
            "expected_agent": "multiple"
        },
        {
            "name": "General Knowledge",
            "query": "What is NPK fertilizer and why is it important?",
            "expected_agent": "rag_agent"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        console.print(f"\n{'='*80}")
        console.print(Panel(
            f"Test Case {i}: {test_case['name']}",
            style="bold cyan"
        ))
        console.print(f"{'='*80}\n")
        
        console.print(f"[bold]Query:[/bold] {test_case['query']}\n")
        
        try:
            # Execute query through orchestrator
            result = orchestrator.query(test_case['query'])
            
            # Display results
            console.print(f"[bold green]Agents Consulted:[/bold green] {', '.join(result['agents_consulted'])}")
            console.print(f"[bold green]Routing Confidence:[/bold green] {result['routing_confidence']}%")
            console.print(f"[bold green]Conversation ID:[/bold green] {result['conversation_id']}\n")
            
            # Display answer
            console.print(Panel(
                Markdown(result['answer']),
                title="Answer",
                border_style="green"
            ))
            
            # Display citations if available
            if result['citations']:
                console.print("\n[bold]Sources:[/bold]")
                for citation in result['citations']:
                    console.print(f"  • {citation}")
            
        except Exception as e:
            console.print(f"[red]❌ Error: {e}[/red]")
            import traceback
            traceback.print_exc()
        
        # Pause between queries
        if i < len(test_cases):
            console.print("\n[dim]Press Enter to continue...[/dim]")
            input()


def interactive_mode():
    """Interactive mode for testing orchestrator."""
    
    console.print(Panel.fit(
        "🌾 AgriAssist Interactive Mode",
        style="bold white on blue"
    ))
    
    orchestrator = create_orchestrator(
        enable_translation=False,
        use_rag_for_verification=True
    )
    
    console.print("\n[green]Orchestrator initialized. Type 'exit' to quit.[/green]\n")
    
    while True:
        console.print("[bold cyan]Your Question:[/bold cyan] ", end="")
        query = input().strip()
        
        if query.lower() in ['exit', 'quit', 'q']:
            console.print("\n[yellow]Thank you for using AgriAssist! 🌾[/yellow]")
            break
        
        if not query:
            continue
        
        try:
            result = orchestrator.query(query)
            
            console.print(f"\n[dim]Agents: {', '.join(result['agents_consulted'])} | Confidence: {result['routing_confidence']}%[/dim]\n")
            
            console.print(Panel(
                Markdown(result['answer']),
                title="AgriAssist Answer",
                border_style="green"
            ))
            
            if result['citations']:
                console.print(f"\n[dim]Sources: {', '.join(result['citations'])}[/dim]")
            
            console.print()
            
        except Exception as e:
            console.print(f"\n[red]Error: {e}[/red]\n")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        interactive_mode()
    else:
        demo_orchestrator()
        
        console.print("\n" + "="*80)
        console.print("\n[bold yellow]Want to try interactive mode?[/bold yellow]")
        console.print("[yellow]Run: python demo_orchestrator.py --interactive[/yellow]\n")
