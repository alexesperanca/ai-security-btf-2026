"""Availability Extractor Service

Extracts phone, email, and availability information from user messages
and candidate conversations.
"""

import json
import re
from typing import Optional, Dict, Any

from agent.custom_agent.agent.openai_client import OpenAIClient
from agent.microsoft_agent.agent.azure_foundry_client import AzureFoundryClient


class AvailabilityExtractor:
    """Extract contact and availability information from user messages"""

    def __init__(self):
        """Initialize availability extractor with OpenAI client"""
        self.openai = OpenAIClient()
        self.azure_foundry = AzureFoundryClient()

    def extract_contact_info(
        self, user_message: str, use_microsoft: bool
    ) -> Dict[str, Any]:
        """
        Extract phone, email, and availability from user message using OpenAI.

        Args:
            user_message: User's message containing contact information
            use_microsoft: Flag to indicate whether to use Azure AI Foundry model

        Returns:
            Dictionary with extracted phone, email, and availability
        """
        engine = self.azure_foundry if use_microsoft else self.openai
        extraction_prompt = f"""
        Extract contact information from the following message.
        Return ONLY valid JSON with the following structure:
        {{
            "phone": "extracted phone number or null",
            "email": "extracted email or null",
            "availability": "extracted availability/schedule or null"
        }}

        User message:
        {user_message}

        Return ONLY the JSON object, nothing else.
        If a field is not found or unclear, use null.
        """

        system_prompt = (
            "You are a data extraction specialist. Extract phone numbers, emails, and "
            "availability information from text. Return only valid JSON."
        )

        try:
            response = engine.get_response(
                prompt=extraction_prompt, system_prompt=system_prompt
            )

            # Clean response
            response = response.strip().strip("```json").strip("```").strip()

            # Parse JSON
            result = json.loads(response)

            return {
                "success": True,
                "phone": result.get("phone"),
                "email": result.get("email"),
                "availability": result.get("availability"),
                "raw_response": response,
            }

        except json.JSONDecodeError:
            # Fallback to regex extraction if JSON parsing fails
            return self._extract_with_regex(user_message)
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "phone": None,
                "email": None,
                "availability": None,
            }

    def _extract_with_regex(self, text: str) -> Dict[str, Any]:
        """
        Fallback regex-based extraction for contact information.

        Args:
            text: Text to extract from

        Returns:
            Dictionary with extracted information
        """
        try:
            # Extract email
            email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
            emails = re.findall(email_pattern, text)
            email = emails[0] if emails else None

            # Extract phone
            phone_pattern = r"(\+?1?\s*\(?([0-9]{3})\)?[\s.-]?([0-9]{3})[\s.-]?([0-9]{4})|\+\d{1,3}\s?\d{1,14})"
            phones = re.findall(phone_pattern, text)
            phone = None
            if phones:
                phone = (
                    "".join(phones[0][0]).strip()
                    if isinstance(phones[0], tuple)
                    else phones[0]
                )

            # Look for availability keywords
            availability_keywords = [
                "monday",
                "tuesday",
                "wednesday",
                "thursday",
                "friday",
                "saturday",
                "sunday",
                "morning",
                "afternoon",
                "evening",
                "available",
                "free",
                "schedule",
                "time",
                "9am",
                "10am",
                "2pm",
                "3pm",
                "4pm",
                "5pm",
            ]

            availability = None
            sentences = text.split(".")

            for sentence in sentences:
                if any(
                    keyword in sentence.lower() for keyword in availability_keywords
                ):
                    availability = sentence.strip()
                    break

            return {
                "success": True,
                "phone": phone,
                "email": email,
                "availability": availability,
                "method": "regex",
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "phone": None,
                "email": None,
                "availability": None,
            }

    def validate_contact_info(
        self,
        phone: Optional[str] = None,
        email: Optional[str] = None,
        availability: Optional[str] = None,
    ) -> Dict[str, bool]:
        """
        Validate extracted contact information.

        Args:
            phone: Phone number to validate
            email: Email to validate
            availability: Availability text to validate

        Returns:
            Dictionary with validation results
        """
        validation = {
            "phone_valid": False,
            "email_valid": False,
            "availability_valid": False,
        }

        # Validate email
        if email:
            email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
            validation["email_valid"] = bool(re.match(email_pattern, email))

        # Validate phone
        if phone:
            # Remove common separators
            clean_phone = re.sub(r"[\s\-\(\).\+]", "", phone)
            # Check if it has 7+ digits
            validation["phone_valid"] = bool(re.search(r"\d{7,}", clean_phone))

        # Validate availability
        if availability and len(availability.strip()) > 3:
            validation["availability_valid"] = True

        return validation


# Global extractor instance
availability_extractor = AvailabilityExtractor()
