"""
Callback system for tracking agent events and logging.
Provides structured JSON logging with timestamps, latency tracking, and token usage.
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from enum import Enum

from rich.console import Console
from rich.json import JSON
from rich.panel import Panel

console = Console()


class EventType(str, Enum):
    """Types of agent events"""
    AGENT_START = "agent_start"
    AGENT_END = "agent_end"
    TOOL_CALL = "tool_call"
    RETRIEVAL = "retrieval"
    VALIDATION = "validation"
    TRANSLATION = "translation"
    ERROR = "error"
    CACHE_HIT = "cache_hit"
    CACHE_MISS = "cache_miss"


class AgentCallback:
    """
    Callback handler for agent events.
    Logs to both console (pretty-printed) and file (JSONL format).
    """
    
    def __init__(
        self,
        log_dir: str = "./logs",
        enable_console: bool = True,
        enable_file: bool = True
    ):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.enable_console = enable_console
        self.enable_file = enable_file
        
        self.log_file = self.log_dir / "agent_events.jsonl"
        self.session_start = datetime.now()
        
        # Track active operations for latency calculation
        self.active_operations: Dict[str, float] = {}
        
    def log_event(
        self,
        event_type: EventType,
        agent_id: str,
        data: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log an agent event with full context"""
        
        timestamp = datetime.now().isoformat()
        
        event = {
            "timestamp": timestamp,
            "event_type": event_type.value,
            "agent_id": agent_id,
            "data": data,
            "metadata": metadata or {}
        }
        
        # Console logging with rich formatting
        if self.enable_console:
            self._log_to_console(event)
        
        # File logging in JSONL format
        if self.enable_file:
            self._log_to_file(event)
    
    def _log_to_console(self, event: Dict[str, Any]) -> None:
        """Pretty-print event to console"""
        event_type = event["event_type"]
        agent_id = event["agent_id"]
        
        # Color-code by event type
        color_map = {
            "agent_start": "green",
            "agent_end": "blue",
            "error": "red",
            "validation": "yellow",
            "cache_hit": "cyan"
        }
        
        color = color_map.get(event_type, "white")
        
        # Create rich panel
        console.print(
            Panel(
                JSON(json.dumps(event, indent=2)),
                title=f"[{color}]{event_type.upper()}[/{color}] - {agent_id}",
                border_style=color
            )
        )
    
    def _log_to_file(self, event: Dict[str, Any]) -> None:
        """Append event to JSONL file"""
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")
    
    def start_operation(self, operation_id: str) -> None:
        """Mark the start of an operation for latency tracking"""
        self.active_operations[operation_id] = time.time()
    
    def end_operation(self, operation_id: str) -> float:
        """Mark the end of an operation and return latency in seconds"""
        if operation_id in self.active_operations:
            start_time = self.active_operations.pop(operation_id)
            return time.time() - start_time
        return 0.0
    
    def agent_start(
        self,
        agent_id: str,
        input_data: Any,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log agent execution start"""
        operation_id = f"{agent_id}_{time.time()}"
        self.start_operation(operation_id)
        
        self.log_event(
            EventType.AGENT_START,
            agent_id,
            {"input": str(input_data)},
            {**(metadata or {}), "operation_id": operation_id}
        )
    
    def agent_end(
        self,
        agent_id: str,
        output_data: Any,
        operation_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log agent execution end with latency"""
        latency = self.end_operation(operation_id)
        
        self.log_event(
            EventType.AGENT_END,
            agent_id,
            {
                "output": str(output_data)[:500],  # Truncate long outputs
                "latency_seconds": round(latency, 3)
            },
            metadata
        )
    
    def log_error(
        self,
        agent_id: str,
        error: Exception,
        context: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log an error with full context"""
        self.log_event(
            EventType.ERROR,
            agent_id,
            {
                "error_type": type(error).__name__,
                "error_message": str(error),
                "context": context or {}
            }
        )
    
    def log_retrieval(
        self,
        agent_id: str,
        query: str,
        results: List[Dict[str, Any]],
        num_results: int
    ) -> None:
        """Log RAG retrieval results"""
        self.log_event(
            EventType.RETRIEVAL,
            agent_id,
            {
                "query": query,
                "num_results": num_results,
                "top_results": results[:3]  # Log top 3 only
            }
        )
    
    def log_validation(
        self,
        agent_id: str,
        original_response: str,
        is_valid: bool,
        confidence: float,
        issues: Optional[List[str]] = None
    ) -> None:
        """Log fact-checking validation results"""
        self.log_event(
            EventType.VALIDATION,
            agent_id,
            {
                "response_preview": original_response[:200],
                "is_valid": is_valid,
                "confidence": confidence,
                "issues": issues or []
            }
        )


# Global callback instance
_global_callback: Optional[AgentCallback] = None


def get_callback() -> AgentCallback:
    """Get or create global callback instance"""
    global _global_callback
    if _global_callback is None:
        _global_callback = AgentCallback()
    return _global_callback


def set_callback(callback: AgentCallback) -> None:
    """Set custom global callback"""
    global _global_callback
    _global_callback = callback
