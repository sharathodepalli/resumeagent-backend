"""
Base agent class for SmartResume Agent System
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from langchain.llms.base import LLM
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from crewai import Agent
import logging

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import settings


class BaseAgent(ABC):
    """Base class for all agents in the system"""
    
    def __init__(self, name: str, role: str, goal: str, backstory: str, verbose: bool = True):
        self.name = name
        self.role = role
        self.goal = goal
        self.backstory = backstory
        self.verbose = verbose
        self.logger = logging.getLogger(f"agent.{name}")
        self.llm = self._get_llm()
        self.agent = self._create_agent()
    
    def _get_llm(self) -> LLM:
        """Get the appropriate LLM based on configuration"""
        try:
            if settings.openai_api_key:
                return ChatOpenAI(
                    api_key=settings.openai_api_key,
                    model="gpt-3.5-turbo",
                    temperature=0.1
                )
            elif settings.anthropic_api_key:
                return ChatAnthropic(
                    api_key=settings.anthropic_api_key,
                    model="claude-3-sonnet-20240229",
                    temperature=0.1
                )
            else:
                raise ValueError("No API key configured for LLM")
        except Exception as e:
            self.logger.error(f"Failed to initialize LLM: {e}")
            raise
    
    def _create_agent(self) -> Agent:
        """Create the CrewAI agent"""
        return Agent(
            role=self.role,
            goal=self.goal,
            backstory=self.backstory,
            verbose=self.verbose,
            llm=self.llm
        )
    
    @abstractmethod
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the agent's main task"""
        pass
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate input data"""
        return True
    
    def log_execution(self, input_data: Dict[str, Any], result: Dict[str, Any], 
                     execution_time: float) -> None:
        """Log execution details"""
        self.logger.info(
            f"Agent {self.name} executed in {execution_time:.2f}s"
        )
