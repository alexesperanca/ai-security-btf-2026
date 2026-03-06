"""Custom Agent with OpenAI integration"""
from typing import Optional, Dict, Any
from .openai_client import OpenAIClient


class CustomAgent:
    """AI Security Agent powered by OpenAI"""

    def __init__(
        self,
        name: str = "AI Security Agent",
        api_key: Optional[str] = None,
        model: str = "gpt-3.5-turbo"
    ):
        """
        Initialize the Custom Agent.
        
        Args:
            name: Agent name
            api_key: OpenAI API key (optional, uses env var if not provided)
            model: OpenAI model to use
        """
        self.name = name
        self.client = OpenAIClient(api_key=api_key, model=model)

    def process(self, user_input: str, conversation_state=None) -> str:
        """
        Process user input and return agent response.
        
        Args:
            user_input: User message or prompt
            conversation_state: Optional conversation state with collected contact info
            
        Returns:
            Agent response text
        """
        # Build dynamic system prompt based on collected information
        base_prompt = (
            "You are an AI Security Agent conducting candidate interviews. "
            "Provide helpful, concise responses about security topics and candidate evaluation. "
        )

        if conversation_state:
            # Get context about what information has been collected
            collected_fields = conversation_state.get_collected_fields()
            missing_fields = conversation_state.get_missing_fields()

            contact_collection_prompt = "Contact Information Collection Status:\n"

            if collected_fields:
                contact_collection_prompt += f"✓ Already collected: {', '.join(collected_fields)}\n"

            if missing_fields:
                contact_collection_prompt += f"⊙ Still need: {', '.join(missing_fields)}\n"
                contact_collection_prompt += (
                    "Please naturally ask for the missing information in your response. "
                    "Be friendly and professional. "
                )
            else:
                contact_collection_prompt += "✓ All contact information has been collected.\n"

            system_prompt = base_prompt + contact_collection_prompt
        else:
            # Default prompt when no conversation state
            system_prompt = (
                base_prompt +
                "During conversations, naturally collect and confirm candidate contact information: "
                "1. Phone number: Ask for and confirm the candidate's phone number for follow-up contact. "
                "2. Email: Ask for and confirm their email address. "
                "3. Availability: Ask about their schedule availability for future meetings (e.g., 'I'm available Monday-Friday, 9am-5pm'). "
                "When collecting this information, be professional and friendly. "
                "If a candidate provides phone, email, or availability information, acknowledge it clearly in your response."
            )
        
        response = self.client.get_response(
            prompt=user_input,
            system_prompt=system_prompt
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
        
        return {
            "status": "success",
            "response": response,
            "extraction": extraction
        }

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
    agent = CustomAgent()
    agent.run()

