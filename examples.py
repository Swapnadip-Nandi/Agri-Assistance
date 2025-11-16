"""
Quick example demonstrating AgriAssist agents in action.
Run this after initializing the vector store.
"""

import sys
import os

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.agents.google_adk.crop_agent import create_crop_agent
from src.agents.langchain.rag_agent import create_rag_agent
from src.utils.translation import get_translator
from src.utils.callbacks import get_callback
from rich.console import Console
from rich.panel import Panel

console = Console()


def example_1_crop_recommendation():
    """Example: Get crop recommendations based on soil and climate"""
    console.print(Panel.fit(
        "[bold cyan]Example 1: Crop Recommendation[/bold cyan]",
        border_style="cyan"
    ))
    
    crop_agent = create_crop_agent()
    
    query = "I have acidic soil with pH 5.2 and expecting heavy monsoon rainfall. Which crop should I plant?"
    console.print(f"\n[yellow]Query:[/yellow] {query}\n")
    
    result = crop_agent.execute(query, context={"region": "Punjab"})
    
    console.print("[green]Response:[/green]")
    console.print(result['output'])
    console.print(f"\n[dim]Agent: {result['agent_id']} | Model: {result['metadata']['model']}[/dim]\n")


def example_2_rag_retrieval():
    """Example: RAG-based factual query with citations"""
    console.print(Panel.fit(
        "[bold cyan]Example 2: RAG Retrieval with Citations[/bold cyan]",
        border_style="cyan"
    ))
    
    rag_agent = create_rag_agent()
    
    query = "What is the recommended NPK ratio for rice cultivation?"
    console.print(f"\n[yellow]Query:[/yellow] {query}\n")
    
    result = rag_agent.execute(query)
    
    console.print("[green]Response:[/green]")
    console.print(result['output'])
    
    console.print("\n[green]Sources:[/green]")
    for i, source in enumerate(result['sources'][:3], 1):
        console.print(f"\n[cyan]Source {i}:[/cyan]")
        console.print(f"  {source['content'][:200]}...")
        console.print(f"  [dim]Citation: {source['citation']}[/dim]")
    
    console.print(f"\n[dim]Agent: {result['agent_id']} | Framework: {result['metadata']['framework']}[/dim]\n")


def example_3_translation():
    """Example: Hindi-English translation"""
    console.print(Panel.fit(
        "[bold cyan]Example 3: Hindi Translation[/bold cyan]",
        border_style="cyan"
    ))
    
    translator = get_translator()
    
    english_text = "Rice is suitable for acidic soil with pH between 5.5 and 7.0"
    console.print(f"\n[yellow]English:[/yellow] {english_text}\n")
    
    # Note: Translation model will be downloaded on first use
    console.print("[dim]Translating to Hindi (first run may take time to download model)...[/dim]\n")
    
    try:
        hindi_text = translator.translate_to_hindi(english_text)
        console.print(f"[green]Hindi:[/green] {hindi_text}\n")
        
        # Translate back
        back_to_english = translator.translate_to_english(hindi_text)
        console.print(f"[green]Back to English:[/green] {back_to_english}\n")
    except Exception as e:
        console.print(f"[red]Translation failed (models may need to be downloaded): {e}[/red]\n")


def example_4_view_logs():
    """Example: View structured logs"""
    console.print(Panel.fit(
        "[bold cyan]Example 4: View Agent Logs[/bold cyan]",
        border_style="cyan"
    ))
    
    log_file = "logs/agent_events.jsonl"
    
    if os.path.exists(log_file):
        import json
        
        console.print(f"\n[yellow]Reading logs from:[/yellow] {log_file}\n")
        
        with open(log_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            recent_events = lines[-5:]  # Last 5 events
            
            console.print("[green]Recent Agent Events:[/green]\n")
            
            for line in recent_events:
                event = json.loads(line)
                console.print(f"[cyan]{event['timestamp']}[/cyan] - {event['event_type'].upper()} - {event['agent_id']}")
                
                if 'latency_seconds' in event.get('data', {}):
                    console.print(f"  Latency: {event['data']['latency_seconds']}s")
                
                console.print()
    else:
        console.print(f"[yellow]No logs found yet. Run some agents first![/yellow]\n")


def main():
    """Run all examples"""
    console.print(Panel.fit(
        "[bold green]AgriAssist Agent Examples[/bold green]\n"
        "Demonstrating multi-agent agricultural advisory system",
        border_style="green",
        title="🌾 AgriAssist Demo"
    ))
    
    try:
        # Example 1: Crop Agent
        example_1_crop_recommendation()
        
        # Example 2: RAG Agent
        example_2_rag_retrieval()
        
        # Example 3: Translation
        # example_3_translation()  # Commented out by default (downloads large models)
        
        # Example 4: View logs
        example_4_view_logs()
        
        console.print(Panel.fit(
            "[bold green]✅ Examples completed successfully![/bold green]\n\n"
            "Check logs/agent_events.jsonl for detailed event logs.\n"
            "See README.md for more usage examples.",
            border_style="green"
        ))
        
    except Exception as e:
        console.print(f"\n[bold red]Error:[/bold red] {e}")
        console.print("\n[yellow]Make sure you've run:[/yellow]")
        console.print("1. python initialize.py")
        console.print("2. Set GOOGLE_API_KEY in .env file")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
