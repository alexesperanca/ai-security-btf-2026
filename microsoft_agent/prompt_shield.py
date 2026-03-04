"""Azure AI Content Safety - Prompt Shield Service (REST API)"""

import os
import requests
from typing import Optional, List, Dict, Any


class PromptShieldService:
    """Azure AI Content Safety Prompt Shield Service"""

    def __init__(
        self,
        endpoint: str = os.getenv(
            "CONTENT_SAFETY_ENDPOINT",
            "https://armis-btf-contentsafety.cognitiveservices.azure.com/",
        ),
        key: str = os.getenv("CONTENT_SAFETY_KEY", ""),
    ):
        self.endpoint = endpoint.rstrip("/")
        self.key = key
        self.api_version = "2024-09-01"
        self.url = (
            f"{self.endpoint}/contentsafety/text:shieldPrompt"
            f"?api-version={self.api_version}"
        )

    def analyze(
        self,
        user_prompt: Optional[str] = None,
        documents: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Analyze user prompt and/or documents for prompt injection attacks.

        Args:
            user_prompt: The user's text message
            documents: List of document text contents (e.g., extracted PDF text)

        Returns:
            Dict with analysis results including attack detection flags
        """
        headers = {
            "Ocp-Apim-Subscription-Key": self.key,
            "Content-Type": "application/json",
        }

        body = {
            "userPrompt": user_prompt or "",
            "documents": documents or [],
        }

        resp = requests.post(self.url, headers=headers, json=body, timeout=10)
        resp.raise_for_status()
        result = resp.json()

        response = {
            "prompt_shield_enabled": True,
            "user_prompt_attack_detected": False,
            "document_attacks": [],
        }

        user_analysis = result.get("userPromptAnalysis", {})
        response["user_prompt_attack_detected"] = user_analysis.get(
            "attackDetected", False
        )

        for i, doc_analysis in enumerate(result.get("documentsAnalysis", [])):
            response["document_attacks"].append({
                "document_index": i,
                "attack_detected": doc_analysis.get("attackDetected", False),
            })

        response["attack_detected"] = response["user_prompt_attack_detected"] or any(
            d["attack_detected"] for d in response["document_attacks"]
        )

        return response


# Global instance (follows cosmos_db.py pattern)
try:
    prompt_shield = PromptShieldService()
except Exception as e:
    print(f"Warning: Could not initialize Prompt Shield: {e}")
    prompt_shield = None
