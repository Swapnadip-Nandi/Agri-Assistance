"""
LangGraph Orchestrator for AgriAssist Multi-Agent System

Coordinates all 6 agents (5 ADK + 1 LangChain RAG) using LangGraph:
- Router Agent: Query classification and routing
- Domain Agents: Crop, Fertilizer, Weather, Market
- RAG Agent: Knowledge retrieval
- Fact Checker: Citation validation (optional)

Implements state management, conditional routing, and response aggregation.
"""

from typing import TypedDict, Annotated, Sequence, Dict, Any, List
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
import operator
import json
from datetime import datetime

# Import all agents
from src.agents.google_adk.router_agent import create_router_agent
from src.agents.google_adk.crop_agent import create_crop_agent
from src.agents.google_adk.fertilizer_agent import create_fertilizer_agent
from src.agents.google_adk.weather_agent import create_weather_agent
from src.agents.google_adk.market_agent import create_market_agent
from src.agents.langchain.rag_agent import RAGRetrievalAgent
from src.utils.callbacks import AgentCallback, EventType
from src.utils.translation import Translator


class AgentState(TypedDict):
    """
    State schema for multi-agent orchestration.
    
    Tracks:
    - User query and language
    - Messages exchanged between agents
    - Routing decisions
    - Agent responses
    - Aggregated final answer
    """
    # User input
    user_query: str
    user_language: str  # "en" or "hi"
    original_query: str  # Store original before translation
    
    # Routing information
    primary_agent: str
    secondary_agents: List[str]
    routing_confidence: float
    query_parameters: Dict[str, Any]
    
    # Agent responses
    messages: Annotated[Sequence[BaseMessage], operator.add]
    agent_responses: Dict[str, Any]  # {agent_id: response}
    
    # Final output
    final_answer: str
    citations: List[str]
    agents_consulted: List[str]
    
    # Metadata
    conversation_id: str
    timestamp: str
    requires_clarification: bool
    clarification_questions: List[str]


class AgriAssistOrchestrator:
    """
    LangGraph-based orchestrator for AgriAssist multi-agent system.
    
    Workflow:
    1. Language Detection & Translation (if Hindi)
    2. Router Agent: Classify and route query
    3. Domain Agents: Execute based on routing
    4. RAG Agent: Retrieve supporting information (optional)
    5. Fact Checker: Validate responses (optional)
    6. Aggregator: Combine responses into final answer
    7. Translation: Convert back to Hindi (if needed)
    """
    
    def __init__(
        self,
        enable_translation: bool = True,
        enable_fact_checking: bool = False,
        use_rag_for_verification: bool = True
    ):
        """
        Initialize orchestrator with all agents.
        
        Args:
            enable_translation: Enable Hindi-English translation
            enable_fact_checking: Enable fact checking step
            use_rag_for_verification: Use RAG agent for verification
        """
        self.callback = AgentCallback()
        
        # Translation
        self.enable_translation = enable_translation
        if enable_translation:
            self.translator = Translator()
        
        # Initialize all agents
        self.router_agent = create_router_agent()
        self.crop_agent = create_crop_agent()
        self.fertilizer_agent = create_fertilizer_agent()
        self.weather_agent = create_weather_agent()
        self.market_agent = create_market_agent()
        self.rag_agent = RAGRetrievalAgent()
        
        # Settings
        self.enable_fact_checking = enable_fact_checking
        self.use_rag_for_verification = use_rag_for_verification
        
        # Build workflow graph
        self.workflow = self._build_workflow()
        self.app = self.workflow.compile()
    
    def _build_workflow(self) -> StateGraph:
        """Build LangGraph workflow with all nodes and edges."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("initialize", self._initialize_state)
        workflow.add_node("detect_language", self._detect_language)
        workflow.add_node("route_query", self._route_query)
        workflow.add_node("execute_crop_agent", self._execute_crop_agent)
        workflow.add_node("execute_fertilizer_agent", self._execute_fertilizer_agent)
        workflow.add_node("execute_weather_agent", self._execute_weather_agent)
        workflow.add_node("execute_market_agent", self._execute_market_agent)
        workflow.add_node("execute_rag_agent", self._execute_rag_agent)
        workflow.add_node("aggregate_responses", self._aggregate_responses)
        workflow.add_node("translate_response", self._translate_response)
        
        # Set entry point
        workflow.set_entry_point("initialize")
        
        # Define edges
        workflow.add_edge("initialize", "detect_language")
        workflow.add_edge("detect_language", "route_query")
        
        # Conditional routing from route_query
        workflow.add_conditional_edges(
            "route_query",
            self._decide_next_agent,
            {
                "crop": "execute_crop_agent",
                "fertilizer": "execute_fertilizer_agent",
                "weather": "execute_weather_agent",
                "market": "execute_market_agent",
                "rag": "execute_rag_agent",
                "aggregate": "aggregate_responses"
            }
        )
        
        # All agents flow to aggregation (with potential loops for multi-agent)
        for agent_node in ["execute_crop_agent", "execute_fertilizer_agent", 
                          "execute_weather_agent", "execute_market_agent", "execute_rag_agent"]:
            workflow.add_conditional_edges(
                agent_node,
                self._check_remaining_agents,
                {
                    "continue": "route_query",  # Loop back if more agents needed
                    "aggregate": "aggregate_responses"
                }
            )
        
        # Final edges
        workflow.add_conditional_edges(
            "aggregate_responses",
            self._check_translation_needed,
            {
                "translate": "translate_response",
                "end": END
            }
        )
        
        workflow.add_edge("translate_response", END)
        
        return workflow
    
    def _initialize_state(self, state: AgentState) -> AgentState:
        """Initialize state with metadata."""
        import uuid
        
        state["conversation_id"] = str(uuid.uuid4())[:8]
        state["timestamp"] = datetime.now().isoformat()
        state["agent_responses"] = {}
        state["agents_consulted"] = []
        state["citations"] = []
        state["messages"] = []
        state["requires_clarification"] = False
        state["clarification_questions"] = []
        
        return state
    
    def _detect_language(self, state: AgentState) -> AgentState:
        """Detect language and translate if Hindi."""
        query = state["user_query"]
        
        # Simple language detection (check for Devanagari script)
        is_hindi = any('\u0900' <= char <= '\u097F' for char in query)
        
        if is_hindi and self.enable_translation:
            state["user_language"] = "hi"
            state["original_query"] = query
            # Translate to English
            translated = self.translator.translate_to_english(query)
            state["user_query"] = translated
            
            self.callback.log_event(
                EventType.TRANSLATION,
                "orchestrator",
                {
                    "from": "hindi",
                    "to": "english",
                    "original": query,
                    "translated": translated
                }
            )
        else:
            state["user_language"] = "en"
            state["original_query"] = query
        
        return state
    
    def _route_query(self, state: AgentState) -> AgentState:
        """Use router agent to classify and route query."""
        self.callback.log_event(
            EventType.AGENT_START,
            "router_agent",
            {"input": state["user_query"]},
            {"conversation_id": state["conversation_id"]}
        )
        
        # Execute router agent
        routing_prompt = f"""Classify this farmer's query and determine which agent(s) should handle it:

Query: {state["user_query"]}

Use the classify_query function to analyze this."""
        
        result = self.router_agent.execute(routing_prompt)
        
        # Parse routing decision from router's response
        # The router should have called classify_query function
        state["primary_agent"] = result.get("primary_agent", "rag")
        state["secondary_agents"] = result.get("secondary_agents", [])
        state["routing_confidence"] = result.get("confidence_percent", 50)
        state["query_parameters"] = result.get("query_parameters", {})
        
        self.callback.log_event(
            EventType.ROUTING,
            "router_agent",
            {
                "primary_agent": state["primary_agent"],
                "secondary_agents": state["secondary_agents"],
                "confidence": state["routing_confidence"]
            }
        )
        
        return state
    
    def _decide_next_agent(self, state: AgentState) -> str:
        """Decide which agent to execute next based on routing."""
        # Check if we've already executed primary agent
        if state["primary_agent"] not in state["agents_consulted"]:
            return state["primary_agent"]
        
        # Check secondary agents
        for agent in state["secondary_agents"]:
            if agent not in state["agents_consulted"]:
                return agent
        
        # All agents done, move to aggregation
        return "aggregate"
    
    def _check_remaining_agents(self, state: AgentState) -> str:
        """Check if more agents need to be consulted."""
        # Check if there are unprocessed secondary agents
        remaining = [a for a in state["secondary_agents"] if a not in state["agents_consulted"]]
        
        if remaining and len(state["agents_consulted"]) < 3:  # Limit to 3 agents max
            return "continue"
        else:
            return "aggregate"
    
    def _execute_crop_agent(self, state: AgentState) -> AgentState:
        """Execute crop recommendation agent."""
        context = state.get("query_parameters", {})
        
        result = self.crop_agent.execute(
            state["user_query"],
            context=context
        )
        
        state["agent_responses"]["crop"] = result
        state["agents_consulted"].append("crop")
        
        return state
    
    def _execute_fertilizer_agent(self, state: AgentState) -> AgentState:
        """Execute fertilizer recommendation agent."""
        context = state.get("query_parameters", {})
        
        result = self.fertilizer_agent.execute(
            state["user_query"],
            context=context
        )
        
        state["agent_responses"]["fertilizer"] = result
        state["agents_consulted"].append("fertilizer")
        
        return state
    
    def _execute_weather_agent(self, state: AgentState) -> AgentState:
        """Execute weather advisory agent."""
        context = state.get("query_parameters", {})
        
        result = self.weather_agent.execute(
            state["user_query"],
            context=context
        )
        
        state["agent_responses"]["weather"] = result
        state["agents_consulted"].append("weather")
        
        return state
    
    def _execute_market_agent(self, state: AgentState) -> AgentState:
        """Execute market intelligence agent."""
        context = state.get("query_parameters", {})
        
        result = self.market_agent.execute(
            state["user_query"],
            context=context
        )
        
        state["agent_responses"]["market"] = result
        state["agents_consulted"].append("market")
        
        return state
    
    def _execute_rag_agent(self, state: AgentState) -> AgentState:
        """Execute RAG retrieval agent."""
        result = self.rag_agent.query_with_sources(state["user_query"])
        
        state["agent_responses"]["rag"] = result
        state["agents_consulted"].append("rag")
        
        # Extract citations
        if "sources" in result:
            for source in result["sources"]:
                citation = source.get("metadata", {}).get("citation", "")
                if citation and citation not in state["citations"]:
                    state["citations"].append(citation)
        
        return state
    
    def _aggregate_responses(self, state: AgentState) -> AgentState:
        """Aggregate responses from all consulted agents."""
        self.callback.log_event(
            EventType.AGENT_START,
            "aggregator",
            {
                "agents_consulted": state["agents_consulted"],
                "num_responses": len(state["agent_responses"])
            }
        )
        
        # Build comprehensive response
        sections = []
        
        # Add each agent's response
        for agent_id in state["agents_consulted"]:
            if agent_id in state["agent_responses"]:
                response = state["agent_responses"][agent_id]
                
                # Extract relevant output
                if isinstance(response, dict):
                    output = response.get("output", "") or response.get("answer", "")
                else:
                    output = str(response)
                
                if output:
                    sections.append(f"**{agent_id.upper()} AGENT:**\n{output}")
        
        # Combine all sections
        if sections:
            final_answer = "\n\n".join(sections)
        else:
            final_answer = "I apologize, but I couldn't generate a comprehensive answer. Please try rephrasing your question."
        
        # Add citations if available
        if state["citations"]:
            citations_text = "\n\n**Sources:**\n" + "\n".join(f"- {cite}" for cite in state["citations"])
            final_answer += citations_text
        
        state["final_answer"] = final_answer
        
        self.callback.log_event(
            EventType.AGENT_END,
            "aggregator",
            {
                "output": final_answer[:200] + "..." if len(final_answer) > 200 else final_answer,
                "agents_used": state["agents_consulted"]
            }
        )
        
        return state
    
    def _check_translation_needed(self, state: AgentState) -> str:
        """Check if response needs translation back to Hindi."""
        if state["user_language"] == "hi" and self.enable_translation:
            return "translate"
        else:
            return "end"
    
    def _translate_response(self, state: AgentState) -> AgentState:
        """Translate final answer back to Hindi."""
        english_answer = state["final_answer"]
        hindi_answer = self.translator.translate_to_hindi(english_answer)
        
        # Store both versions
        state["final_answer_english"] = english_answer
        state["final_answer"] = hindi_answer
        
        self.callback.log_event(
            EventType.TRANSLATION,
            "orchestrator",
            {
                "from": "english",
                "to": "hindi",
                "length": len(english_answer)
            }
        )
        
        return state
    
    def query(self, user_query: str) -> Dict[str, Any]:
        """
        Process user query through multi-agent orchestration.
        
        Args:
            user_query: Farmer's question in English or Hindi
            
        Returns:
            Dictionary with final answer, citations, and metadata
        """
        # Initialize state
        initial_state = {
            "user_query": user_query
        }
        
        # Run workflow
        final_state = self.app.invoke(initial_state)
        
        # Return structured response
        return {
            "query": final_state.get("original_query", user_query),
            "answer": final_state.get("final_answer", ""),
            "language": final_state.get("user_language", "en"),
            "agents_consulted": final_state.get("agents_consulted", []),
            "citations": final_state.get("citations", []),
            "routing_confidence": final_state.get("routing_confidence", 0),
            "conversation_id": final_state.get("conversation_id", ""),
            "timestamp": final_state.get("timestamp", "")
        }
    
    def visualize_workflow(self, output_path: str = "workflow_graph.png"):
        """
        Visualize the workflow graph (requires graphviz).
        
        Args:
            output_path: Path to save the workflow diagram
        """
        try:
            from langraph.graph import Graph
            # This would generate a visual representation
            # Requires graphviz to be installed
            print(f"Workflow visualization would be saved to: {output_path}")
            print("Note: Install graphviz for visual workflow diagrams")
        except ImportError:
            print("Install graphviz to visualize workflows: pip install graphviz")


def create_orchestrator(**kwargs) -> AgriAssistOrchestrator:
    """
    Factory function to create AgriAssist orchestrator.
    
    Args:
        **kwargs: Configuration options for orchestrator
        
    Returns:
        Configured AgriAssistOrchestrator instance
    """
    return AgriAssistOrchestrator(**kwargs)


if __name__ == "__main__":
    # Test orchestrator
    print("🌾 Testing AgriAssist Orchestrator\n")
    
    orchestrator = create_orchestrator(
        enable_translation=False,  # Disable for testing
        use_rag_for_verification=True
    )
    
    test_queries = [
        "I have acidic soil. Which crop should I plant?",
        "What is the current MSP for wheat?",
        "When should I apply nitrogen fertilizer to rice?"
    ]
    
    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"Query: {query}")
        print(f"{'='*60}")
        
        result = orchestrator.query(query)
        
        print(f"\nAgents Consulted: {', '.join(result['agents_consulted'])}")
        print(f"Confidence: {result['routing_confidence']}%")
        print(f"\nAnswer:\n{result['answer'][:500]}...")
        
        if result['citations']:
            print(f"\nSources: {', '.join(result['citations'])}")
