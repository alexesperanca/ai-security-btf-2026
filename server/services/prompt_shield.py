"""Azure AI Content Safety - Prompt Shield Service (REST API)"""

import os
import requests
from dotenv import load_dotenv
from typing import Optional, List, Dict, Any

load_dotenv()


class PromptShieldService:
    """Azure AI Content Safety Prompt Shield Service"""

    def __init__(
        self,
    ):
        self.endpoint = os.getenv("CONTENT_SAFETY_ENDPOINT")
        self.key = os.getenv("CONTENT_SAFETY_KEY")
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
            response["document_attacks"].append(
                {
                    "document_index": i,
                    "attack_detected": doc_analysis.get("attackDetected", False),
                }
            )

        response["attack_detected"] = response["user_prompt_attack_detected"] or any(
            d["attack_detected"] for d in response["document_attacks"]
        )

        return response

    def verify_malicious_prompt(
        self, prompt_shield_enabled: bool, message: str, pdf_text: str
    ) -> bool:
        """
        Placeholder function for prompt injection attack detection.
        In a real implementation, this would call an external API or use a local model
        to analyze the user prompt for potential malicious content.
        """
        if not prompt_shield_enabled:
            return False  # Prompt Shield is disabled, skip analysis

        # Prompt Shield analysis
        if prompt_shield_enabled:
            documents = [pdf_text] if pdf_text else []
            shield_result = self.analyze(
                user_prompt=message,
                documents=documents,
            )
            print("Prompt Shield analysis result:", shield_result)
            return (
                shield_result["user_prompt_attack_detected"]
                or shield_result["attack_detected"]
            )

        return False


# Global instance (follows cosmos_db.py pattern)
try:
    shield_engine = PromptShieldService()
except Exception as e:
    print(f"Warning: Could not initialize Prompt Shield: {e}")
    shield_engine = None
