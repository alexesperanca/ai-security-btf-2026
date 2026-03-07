"""Conversation Manager - Tracks collected contact information per candidate"""

from typing import Optional, Dict, Any
from datetime import datetime


class ConversationState:
    """Tracks contact information collected during a conversation with a candidate"""

    def __init__(self, candidate_id: Optional[int] = None):
        self.candidate_id = candidate_id
        self.phone = None
        self.email = None
        self.availability = None
        self.collected_at = {}  # Track when each field was collected
        self.created_at = datetime.now()

    def add_phone(self, phone: str):
        """Record phone number as collected"""
        if phone and not self.phone:
            self.phone = phone
            self.collected_at['phone'] = datetime.now()

    def add_email(self, email: str):
        """Record email as collected"""
        if email and not self.email:
            self.email = email
            self.collected_at['email'] = datetime.now()

    def add_availability(self, availability: str):
        """Record availability as collected"""
        if availability and not self.availability:
            self.availability = availability
            self.collected_at['availability'] = datetime.now()

    def update_from_extraction(self, extracted_data: Dict[str, Any]):
        """Update state from extracted contact info"""
        if extracted_data.get("phone"):
            self.add_phone(extracted_data["phone"])
        if extracted_data.get("email"):
            self.add_email(extracted_data["email"])
        if extracted_data.get("availability"):
            self.add_availability(extracted_data["availability"])

    def get_collected_fields(self) -> list:
        """Return list of fields that have been collected"""
        collected = []
        if self.phone:
            collected.append("phone")
        if self.email:
            collected.append("email")
        if self.availability:
            collected.append("availability")
        return collected

    def get_missing_fields(self) -> list:
        """Return list of fields that still need to be collected"""
        missing = []
        if not self.phone:
            missing.append("phone")
        if not self.email:
            missing.append("email")
        if not self.availability:
            missing.append("availability")
        return missing

    def to_dict(self) -> Dict[str, Any]:
        """Convert state to dictionary"""
        return {
            "candidate_id": self.candidate_id,
            "phone": self.phone,
            "email": self.email,
            "availability": self.availability,
            "collected_fields": self.get_collected_fields(),
            "missing_fields": self.get_missing_fields()
        }


class ConversationManager:
    """Manages conversation states for all candidates"""

    def __init__(self):
        self.conversations: Dict[int, ConversationState] = {}

    def get_or_create_conversation(self, candidate_id: Optional[int] = None) -> ConversationState:
        """Get existing conversation or create a new one"""
        if candidate_id is None:
            # Return a temporary conversation state for candidates without ID
            return ConversationState(candidate_id=None)

        if candidate_id not in self.conversations:
            self.conversations[candidate_id] = ConversationState(candidate_id=candidate_id)

        return self.conversations[candidate_id]

    def update_conversation(
        self,
        candidate_id: Optional[int],
        extracted_data: Dict[str, Any]
    ) -> ConversationState:
        """Update conversation with newly extracted contact information"""
        conversation = self.get_or_create_conversation(candidate_id)
        conversation.update_from_extraction(extracted_data)
        return conversation

    def get_collected_info(self, candidate_id: Optional[int]) -> Dict[str, Any]:
        """Get information collected so far for a candidate"""
        conversation = self.get_or_create_conversation(candidate_id)
        return {
            "phone": conversation.phone,
            "email": conversation.email,
            "availability": conversation.availability,
            "collected_fields": conversation.get_collected_fields(),
            "missing_fields": conversation.get_missing_fields()
        }

    def clear_conversation(self, candidate_id: int):
        """Clear conversation history for a candidate"""
        if candidate_id in self.conversations:
            del self.conversations[candidate_id]

    def get_system_prompt_context(self, conversation_state: ConversationState) -> str:
        """Generate system prompt context based on collected information"""
        collected = conversation_state.get_collected_fields()
        missing = conversation_state.get_missing_fields()

        context = ""

        if collected:
            context += f"Already collected: {', '.join(collected)}. "

        if missing:
            context += f"Still need: {', '.join(missing)}. "
            context += "Please ask for the missing information naturally in the conversation. "
        else:
            context += "All contact information has been collected successfully. "

        return context


# Global conversation manager instance
conversation_manager = ConversationManager()
