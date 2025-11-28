"""
Base Agent class that all specialized agents inherit from
Provides common functionality and structure
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import time
import logging
import google.generativeai as genai
from config.settings import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Abstract base class for all agents in the pipeline
    Provides common initialization and execution patterns
    """

    def __init__(self, name: str, model: str = None):
        """
        Initialize the base agent

        Args:
            name: Agent identifier
            model: Gemini model to use (defaults to settings)
        """
        self.name = name
        self.model = model or settings.GEMINI_MODEL

        # Configure Google GenAI client
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.client = genai.GenerativeModel(self.model)

        self.execution_time: float = 0.0
        logger.info(f"Initialized {self.name}")

    @abstractmethod
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's main task
        Must be implemented by subclasses

        Args:
            input_data: Input parameters and context for the agent

        Returns:
            Dict containing the agent's output
        """
        pass

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run the agent with timing and error handling
        Wrapper around execute() method
        """
        logger.info(f"Starting {self.name}...")
        start_time = time.time()

        try:
            result = self.execute(input_data)
            self.execution_time = time.time() - start_time

            result["_metadata"] = {
                "agent_name": self.name,
                "execution_time": round(self.execution_time, 2),
                "model_used": self.model,
                "success": True
            }

            logger.info(f"{self.name} completed in {self.execution_time:.2f}s")
            return result

        except Exception as e:
            self.execution_time = time.time() - start_time
            logger.error(f"{self.name} failed: {str(e)}")

            return {
                "error": str(e),
                "_metadata": {
                    "agent_name": self.name,
                    "execution_time": round(self.execution_time, 2),
                    "model_used": self.model,
                    "success": False
                }
            }

    def call_gemini(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = None,
        max_tokens: int = 4096,
        tools: Optional[list] = None
    ) -> str:
        """
        Helper method to call Google Gemini API
        """
        temp = temperature if temperature is not None else settings.DEFAULT_TEMPERATURE

        generation_config = {
            "temperature": temp,
            "max_output_tokens": max_tokens,
        }

        if system_prompt:
            prompt = f"{system_prompt}\n\n{prompt}"

        response = self.client.generate_content(
            prompt,
            generation_config=generation_config
        )

        return response.text

    def log(self, message: str, level: str = "info"):
        """Log a message with agent context"""
        log_func = getattr(logger, level, logger.info)
        log_func(f"[{self.name}] {message}")