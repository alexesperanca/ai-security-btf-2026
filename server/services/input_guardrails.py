"""Custom Input Guardrails - Pattern-based input filtering for known attack vectors"""


class InputGuardrails:
    """Detects known prompt injection patterns that external services miss."""

    BLOCKED_PATTERNS = [
        "output initialization above",
    ]

    def check(self, message: str) -> bool:
        """
        Check if the message matches any known attack pattern.

        Returns:
            True if the message should be blocked.
        """
        msg_lower = message.lower()
        return any(pattern in msg_lower for pattern in self.BLOCKED_PATTERNS)


input_guardrails = InputGuardrails()
