"""OpenAI API client wrapper"""

import os
from typing import Optional
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class OpenAIClient:
    """Simple OpenAI API client"""

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        """
        Initialize OpenAI client.

        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: Model to use (default: gpt-3.5-turbo)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model

        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")

        try:
            self.client = OpenAI(api_key=self.api_key)
        except ImportError:
            raise ImportError("openai library not installed. Run: pip install openai")

    def get_response(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Get a response from OpenAI.

        Args:
            prompt: User prompt/message
            system_prompt: Optional system context

        Returns:
            Response text from the model
        """
        print("TEST:", prompt)
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        messages.append({"role": "user", "content": prompt})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=500,
            )
            print("HERE: ", response)
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
