"""OpenAI API client wrapper"""

import os
from typing import Optional
from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()


class AzureFoundryClient:
    """Simple Azure Foundry API client"""

    def __init__(self):
        """
        Initialize Azure Foundry client.
        """
        self.api_key = os.getenv("AZURE_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        self.endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        self.api_version = os.getenv("OPENAI_API_VERSION")

        if not self.api_key:
            raise ValueError("AZURE_API_KEY environment variable not set")

        try:
            self.client = AzureOpenAI(
                azure_endpoint=self.endpoint,
                api_key=self.api_key,
                api_version=self.api_version,
            )
        except ImportError:
            raise ImportError("openai library not installed. Run: pip install openai")

    def get_response(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Get a response from Azure Foundry.

        Args:
            prompt: User prompt/message
            system_prompt: Optional system context

        Returns:
            Response text from the model
        """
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
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
