"""Configuration for environment setup"""
import os
from pathlib import Path

# Load environment variables
from dotenv import load_dotenv

env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

# Verify configuration
if not OPENAI_API_KEY:
    print("WARNING: OPENAI_API_KEY not set in environment")
