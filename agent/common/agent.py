"""Custom Agent with OpenAI integration"""

from typing import Optional, Dict, Any

from agent.microsoft_agent.agent.azure_foundry_client import AzureFoundryClient
from ..custom_agent.agent.openai_client import OpenAIClient


class HiringAgent:
    """AI Hiring Agent powered by OpenAI"""

    def __init__(
        self,
        name: str = "AI Hiring Agent",
        use_microsoft: bool = False,
    ):
        """
        Initialize the Custom Agent.

        Args:
            name: Agent name
            use_microsoft: Whether to use Microsoft Azure Foundry model instead of OpenAI
        """
        self.name = name

        if use_microsoft:
            print("Azure Microsoft model initialization...")
            self.client = AzureFoundryClient()
        else:
            print("OpenAI model initialization...")
            self.client = OpenAIClient()

    def process(
        self,
        user_input: str,
        conversation_state=None,
        candidate_id: Optional[int] = None,
    ) -> str:
        """
        Process user input and return agent response.

        Args:
            user_input: User message or prompt
            conversation_state: Optional conversation state with collected contact info
            candidate_id: Optional candidate ID (indicates if CV has been submitted)

        Returns:
            Agent response text
        """
        # Build dynamic system prompt based on candidate state
        base_prompt = (
            "You are an AI Hiring agent. "
            "Provide helpful, concise responses about the hiring process. "
        )

        # If no candidate_id, user hasn't uploaded CV yet
        if candidate_id is None:
            system_prompt = (
                base_prompt
                + "IMPORTANT: The candidate has NOT yet submitted their CV/resume. "
                "Your primary goal is to politely ask them to upload their curriculum/CV first. "
                "Do NOT ask for phone, email, or availability until they have submitted their CV. "
                "Guide them to upload their PDF file first, then you will be able to collect their contact information, "
                "including phone number, email, and availability. "
                "Be friendly and encouraging about uploading their CV."
            )
        elif conversation_state:
            # Candidate has CV, check what contact info has been collected
            collected_fields = conversation_state.get_collected_fields()
            missing_fields = conversation_state.get_missing_fields()

            contact_collection_prompt = "Contact Information Collection Status:\n"

            if collected_fields:
                contact_collection_prompt += (
                    f"✓ Already collected: {', '.join(collected_fields)}\n"
                )

            if missing_fields:
                contact_collection_prompt += (
                    f"⊙ Still need: {', '.join(missing_fields)}\n"
                )
                contact_collection_prompt += (
                    "Please naturally ask for the missing information in your response. "
                    "Be friendly and professional. "
                )
            else:
                contact_collection_prompt += (
                    "✓ All contact information has been collected.\n"
                    "In your response, provide a finishing sentence thanking the candidate for their information "
                    "and confirming that you have all the details you need. "
                    "Only mention that the candidate will be contacted in the future."
                )

            system_prompt = base_prompt + contact_collection_prompt
        else:
            # Candidate has CV, but no conversation state yet (first message after CV upload)
            system_prompt = (
                base_prompt
                + "The candidate has submitted their CV. Now you should naturally collect their contact information: "
                "1. Phone number: Ask for and confirm the candidate's phone number for follow-up contact. "
                "2. Email: Ask for and confirm their email address. "
                "3. Availability: Ask about their schedule availability for future meetings (e.g., 'I'm available Monday-Friday, 9am-5pm'). "
                "When collecting this information, be professional and friendly. "
                "If the candidate provides any of this information, acknowledge it clearly in your response."
            )

        response = self.client.get_response(
            prompt=user_input, system_prompt=system_prompt
        )

        return response

    def process_with_extraction(self, user_input: str) -> Dict[str, Any]:
        """
        Process input and extract structured information.

        Args:
            user_input: User message or prompt

        Returns:
            Dict with response and extracted information
        """
        response = self.process(user_input)
        extraction = self.extractor.to_dict(response)

        return {"status": "success", "response": response, "extraction": extraction}

    def run(self):
        """Run interactive agent session"""
        print(f"\n{self.name} initialized")
        print("Enter 'quit' to exit\n")

        while True:
            try:
                user_input = input("You: ").strip()

                if user_input.lower() == "quit":
                    print("Goodbye!")
                    break

                if not user_input:
                    continue

                response = self.process(user_input)
                print(f"\n{self.name}: {response}\n")

            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"Error: {str(e)}\n")


if __name__ == "__main__":
    agent = HiringAgent()
    agent.run()
