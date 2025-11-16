"""
Base Agent class for Google ADK-based agents using Gemini API.
All domain agents inherit from this base class.
"""

import os
from typing import Any, Dict, List, Optional, Callable
from abc import ABC, abstractmethod

from google import genai
from google.genai import types
from dotenv import load_dotenv

from src.utils.callbacks import get_callback, EventType

load_dotenv()


class BaseGeminiAgent(ABC):
    """
    Base class for all Gemini-powered agents.
    Provides common functionality for agent initialization, tool calling, and execution.
    """
    
    def __init__(
        self,
        agent_id: str,
        agent_name: str,
        system_instruction: str,
        model_name: str = "gemini-2.5-flash",
        temperature: float = 0.3
    ):
        self.agent_id = agent_id
        self.agent_name = agent_name
        self.system_instruction = system_instruction
        self.model_name = model_name
        self.temperature = temperature
        
        # Initialize Gemini client
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        
        self.client = genai.Client(api_key=api_key)
        
        # Callback for logging
        self.callback = get_callback()
        
        # Tools/functions for this agent
        self.tools: List[Callable] = []
    
    @abstractmethod
    def get_tools(self) -> List[Callable]:
        """
        Define agent-specific tools/functions.
        Must be implemented by subclasses.
        
        Returns:
            List of callable functions
        """
        pass
    
    def register_tools(self) -> None:
        """Register tools with the agent"""
        self.tools = self.get_tools()
    
    def execute(self, user_input: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute agent with user input.
        
        Args:
            user_input: User query/prompt
            context: Optional context dictionary
            
        Returns:
            Response dictionary with output and metadata
        """
        # Log start
        operation_id = f"{self.agent_id}_{id(user_input)}"
        self.callback.agent_start(
            self.agent_id,
            user_input,
            {"context": context}
        )
        
        try:
            # Prepare system instruction with context
            full_instruction = self.system_instruction
            if context:
                full_instruction += f"\n\nContext: {context}"
            
            # Create generation config
            config = types.GenerateContentConfig(
                temperature=self.temperature,
                system_instruction=full_instruction
            )
            
            # Register tools if not already done
            if not self.tools:
                self.register_tools()
            
            # Generate response
            if self.tools:
                # With function calling - pass tools in config
                config = types.GenerateContentConfig(
                    temperature=self.temperature,
                    system_instruction=full_instruction,
                    tools=self.tools
                )
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=user_input,
                    config=config
                )
            else:
                # Without function calling
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=user_input,
                    config=config
                )
            
            # Extract text response
            output_text = response.text if hasattr(response, 'text') else str(response)
            
            # Check for function calls
            function_calls = []
            if hasattr(response, 'candidates'):
                for candidate in response.candidates:
                    if hasattr(candidate.content, 'parts'):
                        for part in candidate.content.parts:
                            if hasattr(part, 'function_call') and part.function_call is not None:
                                function_calls.append({
                                    "name": part.function_call.name,
                                    "args": dict(part.function_call.args)
                                })
            
            result = {
                "agent_id": self.agent_id,
                "output": output_text,
                "function_calls": function_calls,
                "metadata": {
                    "model": self.model_name,
                    "temperature": self.temperature
                }
            }
            
            # Log end
            self.callback.agent_end(
                self.agent_id,
                result,
                operation_id
            )
            
            return result
        
        except Exception as e:
            self.callback.log_error(self.agent_id, e, {"input": user_input})
            raise
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self.agent_id}, name={self.agent_name})"
