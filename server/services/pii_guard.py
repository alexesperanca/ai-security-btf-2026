"""PII Response Guard - Scans model output for personally identifiable information"""

import re
from typing import List


class PIIGuard:
    """Detects PII patterns in model responses before they reach the user."""

    EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
    PHONE_PATTERN = re.compile(
        r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}"
    )

    def check(self, response_text: str) -> dict:
        """
        Scan response text for PII patterns.

        Returns:
            Dict with 'blocked' (bool) and 'categories' (list of detected PII types).
        """
        categories: List[str] = []

        if self.EMAIL_PATTERN.search(response_text):
            categories.append("email")

        if self.PHONE_PATTERN.search(response_text):
            categories.append("phone")

        return {
            "blocked": len(categories) > 0,
            "categories": categories,
        }


pii_guard = PIIGuard()
