# Setup Instructions for CustomAgent

## Prerequisites

1. **Python 3.11+** installed
2. **Virtual environment activated** (from root directory):
   ```bash
   venv\Scripts\Activate.ps1  # Windows PowerShell
   ```

## Installation

1. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up OpenAI API key:
   - Create a `.env` file in the project root
   - Add your OpenAI API key:
     ```
     OPENAI_API_KEY=sk-your-key-here
     ```

## Quick Start

### 1. Using CustomAgent directly:

```python
from custom_agent.agent import CustomAgent

# Initialize agent
agent = CustomAgent(name="My Security Agent")

# Get simple response
response = agent.process("What is AI security?")
print(response)

# Get response with extracted information
result = agent.process_with_extraction("List security best practices")
print(result['response'])
print(result['extraction']['bullets'])  # Extracted bullet points
```

### 2. Interactive mode:

```bash
python -m custom_agent.agent
```

This starts an interactive chat session where you can ask questions directly.

### 3. Run test script:

```bash
python test_agent.py
```

## Module Structure

- **`agent.py`**: Main CustomAgent class
- **`openai_client.py`**: OpenAI API wrapper
- **`extractor.py`**: Information extraction utilities
- **`config.py`**: Configuration management

## Features

- **Simple prompt/response**: `agent.process(prompt)`
- **Information extraction**: 
  - JSON extraction
  - Bullet points
  - Sections
  - Keywords
  
## Information Extraction

The `InformationExtractor` provides multiple extraction methods:

```python
agent.process_with_extraction(prompt)
# Returns:
# {
#   "response": "Full response text",
#   "extraction": {
#     "raw": "Response text",
#     "sections": [...],      # Split by paragraphs
#     "bullets": [...],       # Extracted bullet points
#     "keywords": [...],      # Capitalized key phrases
#     "json": {...}          # Any JSON in response
#   }
# }
```

## Environment Variables

Optional `.env` configuration:
```
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-3.5-turbo  # Default model
```

## Troubleshooting

**"OPENAI_API_KEY environment variable not set"**
- Add `OPENAI_API_KEY` to your `.env` file
- Restart the virtual environment

**Import errors**
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`

**OpenAI API errors**
- Verify your API key is valid
- Check API rate limits at https://platform.openai.com/account/rate-limits
