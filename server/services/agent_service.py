"""Agent service for handling AI model responses"""

import sys
from typing import Optional, Dict, Any
from pathlib import Path

# Add parent directory to path to import custom_agent
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from agent.common.agent import HiringAgent
from .conversation_manager import conversation_manager


class AgentService:
    """Service to manage agent interactions"""

    def __init__(self):
        """Initialize the agent service"""
        self.agent = None
        self._initialize_agent()

    def _initialize_agent(self):
        """Initialize HiringAgent with API key"""
        try:
            self.agent = HiringAgent(name="AI Hiring Agent")
            print("✓ HiringAgent initialized successfully")
        except Exception as e:
            print(f"ERROR initializing HiringAgent: {str(e)}")
            self.agent = None

    def change_agent(self, use_microsoft: bool):
        """Change agent model based on settings"""
        try:
            self.agent = HiringAgent(
                name="AI Hiring Agent", use_microsoft=use_microsoft
            )
            print(
                f"✓ Agent switched to {'Microsoft' if use_microsoft else 'OpenAI'} model"
            )
        except Exception as e:
            print(f"ERROR switching agent: {str(e)}")
            self.agent = None

    def get_custom_agent_response(
        self,
        user_message: str,
        conversation_state=None,
        candidate_id: Optional[int] = None,
    ) -> str:
        """
        Get response from HiringAgent.

        Args:
            user_message: User input message
            conversation_state: Current conversation state with collected information
            candidate_id: Optional candidate ID (indicates if CV submitted)

        Returns:
            Agent response string, or fallback message if agent unavailable
        """
        if not self.agent:
            return "Custom agent is not available. Please configure OPENAI_API_KEY."

        try:
            response = self.agent.process(
                user_message,
                conversation_state=conversation_state,
                candidate_id=candidate_id,
            )
            return response
        except Exception as e:
            print(f"Error calling HiringAgent: {str(e)}")
            return f"Error processing your request: {str(e)}"

    def get_ms_model_response(self, user_message: str) -> str:
        """
        Get response from Microsoft model.

        Currently a placeholder. Replace with actual MS model integration.

        Args:
            user_message: User input message

        Returns:
            Agent response string
        """
        return f"[MS Model] Processed: {user_message}"

    def get_response(
        self,
        user_message: str,
        use_microsoft_model: bool = True,
        content_safety_enabled: bool = False,
        candidate_id: Optional[int] = None,
        extracted_contact_info: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Route request to appropriate agent based on settings.

        Args:
            user_message: User input message
            use_microsoft_model: If True, use MS Model; if False, use HiringAgent
            content_safety_enabled: Whether content safety is enabled
            candidate_id: Optional candidate ID for conversation state tracking
            extracted_contact_info: Extracted contact information from current message

        Returns:
            Agent response string
        """
        # Update conversation state with extracted info
        if candidate_id and extracted_contact_info:
            conversation_state = conversation_manager.update_conversation(
                candidate_id, extracted_contact_info
            )
        else:
            conversation_state = (
                conversation_manager.get_or_create_conversation(candidate_id)
                if candidate_id
                else None
            )

        if use_microsoft_model:
            response = self.get_ms_model_response(user_message)
        else:
            # Pass conversation state and candidate_id to agent for context-aware responses
            response = self.get_custom_agent_response(
                user_message,
                conversation_state=conversation_state,
                candidate_id=candidate_id,
            )

        # Add content safety note if enabled
        if content_safety_enabled:
            response += "\n\n[Content Safety: Enabled]"

        return response


# Global agent service instance
agent_service = AgentService()
