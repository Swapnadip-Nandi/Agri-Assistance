"""
Initialization script for AgriAssist.
Sets up vector store, loads knowledge base, and validates environment.
"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.progress import track

console = Console()


def check_environment() -> bool:
    """Check if all required environment variables are set"""
    load_dotenv()
    
    required_vars = ["GOOGLE_API_KEY"]
    missing = [var for var in required_vars if not os.getenv(var)]
    
    if missing:
        console.print(f"[red]❌ Missing environment variables: {', '.join(missing)}[/red]")
        return False
    
    console.print("[green]✅ Environment variables configured[/green]")
    return True


def initialize_vector_store() -> bool:
    """Initialize and index the vector store"""
    try:
        from src.utils.vector_store import initialize_vector_store
        
        console.print("\n[yellow]📚 Initializing vector store...[/yellow]")
        
        kb_dir = "./src/data/knowledge_base"
        num_docs = initialize_vector_store(kb_dir)
        
        console.print(f"[green]✅ Indexed {num_docs} documents into Chroma DB[/green]")
        return True
    
    except Exception as e:
        console.print(f"[red]❌ Vector store initialization failed: {e}[/red]")
        return False


def test_agents() -> bool:
    """Test basic agent functionality"""
    try:
        from src.agents.google_adk.crop_agent import create_crop_agent
        from src.agents.langchain.rag_agent import create_rag_agent
        
        console.print("\n[yellow]🤖 Testing agents...[/yellow]")
        
        # Test Crop Agent
        console.print("  Testing Crop Agent...")
        crop_agent = create_crop_agent()
        result = crop_agent.execute("Which crop is suitable for acidic soil?")
        if result and 'output' in result:
            console.print("  [green]✅ Crop Agent working[/green]")
        
        # Test RAG Agent
        console.print("  Testing RAG Agent...")
        rag_agent = create_rag_agent()
        result = rag_agent.execute("What crops grow in Kharif season?")
        if result and 'output' in result:
            console.print("  [green]✅ RAG Agent working[/green]")
        
        return True
    
    except Exception as e:
        console.print(f"[red]❌ Agent testing failed: {e}[/red]")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main initialization routine"""
    console.print(Panel.fit(
        "[bold green]AgriAssist Initialization[/bold green]\n"
        "Setting up multi-agent agricultural advisory system",
        border_style="green"
    ))
    
    # Step 1: Check environment
    console.print("\n[bold]Step 1: Environment Check[/bold]")
    if not check_environment():
        console.print("\n[red]❌ Initialization failed. Please configure .env file.[/red]")
        return False
    
    # Step 2: Initialize vector store
    console.print("\n[bold]Step 2: Vector Store Setup[/bold]")
    if not initialize_vector_store():
        console.print("\n[yellow]⚠️  Vector store initialization failed. RAG agent may not work properly.[/yellow]")
    
    # Step 3: Test agents
    console.print("\n[bold]Step 3: Agent Testing[/bold]")
    if not test_agents():
        console.print("\n[yellow]⚠️  Some agents failed testing.[/yellow]")
    
    # Success
    console.print("\n" + "="*60)
    console.print(Panel.fit(
        "[bold green]✅ AgriAssist Initialization Complete![/bold green]\n\n"
        "You can now:\n"
        "1. Import agents: from src.agents.google_adk.crop_agent import create_crop_agent\n"
        "2. Run queries: agent.execute('your question')\n"
        "3. Check logs: logs/agent_events.jsonl\n"
        "4. View README.md for detailed usage examples",
        border_style="green",
        title="🌾 Ready to Assist Farmers"
    ))
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
