"""Simple Microsoft Agent"""


class MicrosoftAgent:
    """Base Microsoft Agent"""

    def __init__(self, name: str = "MicrosoftAgent"):
        self.name = name

    def process(self, input_data: str) -> str:
        """Process input and return result"""
        return f"[{self.name}] Processed: {input_data}"

    def run(self):
        """Run the agent"""
        print(f"{self.name} is running...")


if __name__ == "__main__":
    agent = MicrosoftAgent()
    agent.run()
    print(agent.process("test input"))
