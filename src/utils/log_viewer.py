"""
Log Viewer Utility for AgriAssist

Parse and display agent_events.jsonl logs with:
- Filtering by agent, event type, time range
- Summary statistics
- Error analysis
- Performance metrics
"""

import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.tree import Tree
from rich.syntax import Syntax
from collections import Counter, defaultdict

console = Console()


class LogViewer:
    """
    Parse and display AgriAssist event logs.
    """
    
    def __init__(self, log_file: str = "logs/agent_events.jsonl"):
        """
        Initialize log viewer.
        
        Args:
            log_file: Path to JSONL log file
        """
        self.log_file = Path(log_file)
        self.events = []
        
        if self.log_file.exists():
            self.load_logs()
        else:
            console.print(f"[yellow]Log file not found: {log_file}[/yellow]")
    
    def load_logs(self):
        """Load all events from log file."""
        with open(self.log_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    event = json.loads(line.strip())
                    self.events.append(event)
                except json.JSONDecodeError:
                    continue
        
        console.print(f"[green]Loaded {len(self.events)} events from {self.log_file}[/green]\n")
    
    def filter_events(
        self,
        agent_id: Optional[str] = None,
        event_type: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """
        Filter events by criteria.
        
        Args:
            agent_id: Filter by agent ID
            event_type: Filter by event type
            start_time: Filter events after this time
            end_time: Filter events before this time
            
        Returns:
            Filtered list of events
        """
        filtered = self.events
        
        if agent_id:
            filtered = [e for e in filtered if e.get("agent_id") == agent_id]
        
        if event_type:
            filtered = [e for e in filtered if e.get("event_type") == event_type]
        
        if start_time:
            filtered = [e for e in filtered if datetime.fromisoformat(e.get("timestamp", "")) >= start_time]
        
        if end_time:
            filtered = [e for e in filtered if datetime.fromisoformat(e.get("timestamp", "")) <= end_time]
        
        return filtered
    
    def get_summary_stats(self) -> Dict[str, Any]:
        """Calculate summary statistics for all events."""
        if not self.events:
            return {}
        
        stats = {
            "total_events": len(self.events),
            "unique_agents": len(set(e.get("agent_id") for e in self.events)),
            "event_types": dict(Counter(e.get("event_type") for e in self.events)),
            "agents": dict(Counter(e.get("agent_id") for e in self.events))
        }
        
        # Time range
        timestamps = [datetime.fromisoformat(e.get("timestamp", "")) for e in self.events if e.get("timestamp")]
        if timestamps:
            stats["time_range"] = {
                "start": min(timestamps).isoformat(),
                "end": max(timestamps).isoformat(),
                "duration": str(max(timestamps) - min(timestamps))
            }
        
        # Error count
        errors = [e for e in self.events if e.get("event_type") == "error"]
        stats["errors"] = len(errors)
        
        # Average latencies
        latencies = []
        for e in self.events:
            if e.get("event_type") == "agent_end":
                latency = e.get("data", {}).get("latency_seconds", 0)
                if latency > 0:
                    latencies.append(latency)
        
        if latencies:
            stats["performance"] = {
                "avg_latency_sec": round(sum(latencies) / len(latencies), 2),
                "min_latency_sec": round(min(latencies), 2),
                "max_latency_sec": round(max(latencies), 2)
            }
        
        return stats
    
    def display_summary(self):
        """Display summary statistics."""
        stats = self.get_summary_stats()
        
        if not stats:
            console.print("[yellow]No events to summarize[/yellow]")
            return
        
        console.print(Panel.fit("📊 Log Summary", style="bold cyan"))
        
        # Basic stats
        table = Table(show_header=False, box=None)
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        
        table.add_row("Total Events", str(stats["total_events"]))
        table.add_row("Unique Agents", str(stats["unique_agents"]))
        table.add_row("Errors", str(stats["errors"]))
        
        if "time_range" in stats:
            table.add_row("Time Range", f"{stats['time_range']['start']} to {stats['time_range']['end']}")
            table.add_row("Duration", stats["time_range"]["duration"])
        
        if "performance" in stats:
            perf = stats["performance"]
            table.add_row("Avg Latency", f"{perf['avg_latency_sec']}s")
            table.add_row("Min/Max Latency", f"{perf['min_latency_sec']}s / {perf['max_latency_sec']}s")
        
        console.print(table)
        console.print()
        
        # Event types
        console.print("[bold]Event Types:[/bold]")
        for event_type, count in sorted(stats["event_types"].items(), key=lambda x: x[1], reverse=True):
            console.print(f"  • {event_type}: {count}")
        console.print()
        
        # Agents
        console.print("[bold]Agents:[/bold]")
        for agent, count in sorted(stats["agents"].items(), key=lambda x: x[1], reverse=True):
            console.print(f"  • {agent}: {count}")
        console.print()
    
    def display_event_details(self, event: Dict[str, Any]):
        """Display detailed view of a single event."""
        timestamp = event.get("timestamp", "N/A")
        event_type = event.get("event_type", "unknown")
        agent_id = event.get("agent_id", "unknown")
        
        # Color code by event type
        color_map = {
            "agent_start": "blue",
            "agent_end": "green",
            "error": "red",
            "routing": "magenta",
            "retrieval": "cyan",
            "translation": "yellow"
        }
        color = color_map.get(event_type, "white")
        
        panel = Panel(
            Syntax(json.dumps(event, indent=2), "json", theme="monokai"),
            title=f"{event_type.upper()} - {agent_id}",
            subtitle=timestamp,
            border_style=color
        )
        
        console.print(panel)
    
    def display_recent_events(self, count: int = 10):
        """Display most recent events."""
        console.print(Panel.fit(f"📜 Recent Events (Last {count})", style="bold yellow"))
        
        recent = self.events[-count:] if len(self.events) > count else self.events
        
        for event in recent:
            self.display_event_details(event)
            console.print()
    
    def display_errors(self):
        """Display all error events."""
        errors = [e for e in self.events if e.get("event_type") == "error"]
        
        if not errors:
            console.print("[green]✅ No errors found![/green]\n")
            return
        
        console.print(Panel.fit(f"❌ Errors ({len(errors)})", style="bold red"))
        
        for error in errors:
            timestamp = error.get("timestamp", "N/A")
            agent_id = error.get("agent_id", "unknown")
            error_data = error.get("data", {})
            error_type = error_data.get("error_type", "Unknown")
            error_msg = error_data.get("error_message", "No message")
            
            console.print(f"[bold]{timestamp} - {agent_id}[/bold]")
            console.print(f"[red]{error_type}: {error_msg[:150]}...[/red]\n")
    
    def display_agent_timeline(self, agent_id: str):
        """Display timeline of events for specific agent."""
        agent_events = self.filter_events(agent_id=agent_id)
        
        if not agent_events:
            console.print(f"[yellow]No events found for agent: {agent_id}[/yellow]")
            return
        
        console.print(Panel.fit(f"⏱️  Timeline for {agent_id}", style="bold cyan"))
        
        tree = Tree(f"[bold]{agent_id}[/bold] ({len(agent_events)} events)")
        
        for event in agent_events:
            timestamp = event.get("timestamp", "N/A")
            event_type = event.get("event_type", "unknown")
            
            branch = tree.add(f"[cyan]{timestamp}[/cyan] - {event_type}")
            
            # Add key data
            data = event.get("data", {})
            if "input" in data:
                branch.add(f"Input: {data['input'][:80]}...")
            if "output" in data:
                output = str(data['output'])[:80]
                branch.add(f"Output: {output}...")
            if "latency_seconds" in data:
                branch.add(f"Latency: {data['latency_seconds']}s")
        
        console.print(tree)
        console.print()
    
    def export_filtered_logs(
        self,
        output_file: str,
        agent_id: Optional[str] = None,
        event_type: Optional[str] = None
    ):
        """Export filtered logs to new file."""
        filtered = self.filter_events(agent_id=agent_id, event_type=event_type)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            for event in filtered:
                f.write(json.dumps(event) + '\n')
        
        console.print(f"[green]✅ Exported {len(filtered)} events to {output_file}[/green]\n")


def interactive_viewer():
    """Interactive log viewer with menu."""
    viewer = LogViewer()
    
    if not viewer.events:
        console.print("[red]No logs available. Run some agents first![/red]")
        return
    
    while True:
        console.print("\n" + "="*60)
        console.print(Panel.fit("🌾 AgriAssist Log Viewer", style="bold green"))
        console.print("="*60 + "\n")
        
        console.print("[bold cyan]Options:[/bold cyan]")
        console.print("  1. Summary Statistics")
        console.print("  2. Recent Events")
        console.print("  3. View Errors")
        console.print("  4. Agent Timeline")
        console.print("  5. Filter Events")
        console.print("  6. Export Logs")
        console.print("  7. Exit")
        
        console.print("\n[yellow]Choose option (1-7):[/yellow] ", end="")
        choice = input().strip()
        
        if choice == '1':
            console.print()
            viewer.display_summary()
        
        elif choice == '2':
            console.print("\n[yellow]How many events? (default 10):[/yellow] ", end="")
            count = input().strip()
            count = int(count) if count.isdigit() else 10
            console.print()
            viewer.display_recent_events(count)
        
        elif choice == '3':
            console.print()
            viewer.display_errors()
        
        elif choice == '4':
            console.print("\n[yellow]Enter agent ID:[/yellow] ", end="")
            agent_id = input().strip()
            console.print()
            viewer.display_agent_timeline(agent_id)
        
        elif choice == '5':
            console.print("\n[yellow]Filter by agent ID (or Enter for all):[/yellow] ", end="")
            agent_id = input().strip() or None
            
            console.print("[yellow]Filter by event type (or Enter for all):[/yellow] ", end="")
            event_type = input().strip() or None
            
            filtered = viewer.filter_events(agent_id=agent_id, event_type=event_type)
            console.print(f"\n[green]Found {len(filtered)} matching events[/green]\n")
            
            for event in filtered[:10]:
                viewer.display_event_details(event)
        
        elif choice == '6':
            console.print("\n[yellow]Output file name:[/yellow] ", end="")
            output_file = input().strip()
            
            console.print("[yellow]Filter by agent ID (or Enter for all):[/yellow] ", end="")
            agent_id = input().strip() or None
            
            console.print("[yellow]Filter by event type (or Enter for all):[/yellow] ", end="")
            event_type = input().strip() or None
            
            console.print()
            viewer.export_filtered_logs(output_file, agent_id=agent_id, event_type=event_type)
        
        elif choice == '7':
            console.print("\n[green]Thanks for using AgriAssist Log Viewer! 🌾[/green]\n")
            break
        
        else:
            console.print("\n[red]Invalid option. Please choose 1-7.[/red]")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--summary":
        # Quick summary mode
        viewer = LogViewer()
        viewer.display_summary()
    elif len(sys.argv) > 1 and sys.argv[1] == "--errors":
        # Show errors only
        viewer = LogViewer()
        viewer.display_errors()
    else:
        # Interactive mode
        interactive_viewer()
