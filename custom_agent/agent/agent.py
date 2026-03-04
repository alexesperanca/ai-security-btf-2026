"""Custom Agent with OpenAI integration"""
from typing import Optional, Dict, Any
from .openai_client import OpenAIClient
from .extractor import InformationExtractor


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
        self.extractor = InformationExtractor()

    def process(self, user_input: str) -> str:
        """
        Process user input and return agent response.
        
        Args:
            user_input: User message or prompt
            
        Returns:
            Agent response text
        """
        system_prompt = (
            "You are an AI Security Agent. Provide helpful, concise responses about "
            "security topics and candidate evaluation."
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

