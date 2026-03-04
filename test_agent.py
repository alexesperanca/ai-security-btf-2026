"""Test script for CustomAgent"""
from custom_agent.agent import CustomAgent

# Example 1: Simple prompt response
print("=" * 60)
print("EXAMPLE 1: Simple Prompt Response")
print("=" * 60)

agent = CustomAgent(name="Security Agent")

prompt = "What are the top 3 security features I should look for in a candidate?"
response = agent.process(prompt)
print(f"\nPrompt: {prompt}")
print(f"\nResponse:\n{response}\n")


# Example 2: Response with information extraction
print("=" * 60)
print("EXAMPLE 2: Response with Information Extraction")
print("=" * 60)

prompt = "List the main security certifications for cloud professionals"
result = agent.process_with_extraction(prompt)

print(f"\nPrompt: {prompt}")
print(f"\nRaw Response:\n{result['response']}\n")

print("Extracted Information:")
print(f"  - Sections: {len(result['extraction']['sections'])} found")
print(f"  - Bullet points: {len(result['extraction']['bullets'])} found")
print(f"  - Keywords: {result['extraction']['keywords']}")
if result['extraction']['json']:
    print(f"  - JSON data found: {result['extraction']['json']}")
print()
