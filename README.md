# AI Security BTF 2026

Repository demonstrating Microsoft capabilities in AI Security for the BTF 2026 seminary.

## Overview

This project is a full-stack application featuring a React TypeScript frontend, FastAPI backend, and dual agent implementations for security analysis. The application provides a chat interface where users can submit messages and PDF documents for processing.

## Project Structure

```
ai-security-btf-2026/
├── webapp/                          # React + TypeScript + MaterialUI frontend
├── server/                          # FastAPI backend
│   └── utils/
│       ├── validation.py            # File validation (PDF only)
│       └── pdf_extractor.py         # PDF text extraction for security analysis
├── custom_agent/                    # Custom agent with SQLite database
├── microsoft_agent/                 # Microsoft agent with Azure Cosmos DB
│   ├── agent/agent.py               # Agent implementation
│   ├── database/cosmos_db.py        # Cosmos DB manager
│   └── prompt_shield.py             # Azure AI Content Safety - Prompt Shield
├── requirements.txt                 # Python dependencies
├── .env                             # Azure credentials (not committed - see setup)
└── venv/                            # Python virtual environment (create this)
```

## Prerequisites

- **Node.js** 18+ (for webapp)
- **Python** 3.11+ (for server)
- **npm** or **yarn** (for frontend package management)

## Setup

### Backend Setup

1. **Create a Python virtual environment** (use Python 3.11):
   ```bash
   python3.11 -m venv venv
   ```

2. **Activate the virtual environment**:
   - On Windows:
     ```bash
     .\venv\Scripts\Activate.ps1
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

3. **Create a `.env` file** in the project root with your Azure credentials:
   ```env
   CONTENT_SAFETY_ENDPOINT=https://<your-resource>.cognitiveservices.azure.com/
   CONTENT_SAFETY_KEY=<your-key>
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the server**:
   ```bash
   python server/main.py
   ```
   The API will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to webapp directory**:
   ```bash
   cd webapp
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start development server**:
   ```bash
   npm run dev
   ```
   The app will be available at `http://localhost:3000`

## API Documentation

Once the server is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Key Endpoints

- `GET /api/v1/health` - Health check
- `POST /api/v1/message` - Submit message and/or PDF file (includes Prompt Shield analysis when enabled)
- `GET /api/v1/response` - Get agent response
- `POST /api/v1/settings/toggle-prompt-shield` - Toggle Prompt Shield on/off
- `POST /api/v1/settings/toggle-purview-shield` - Toggle Purview Shield on/off
- `POST /api/v1/settings/toggle-ms-model` - Toggle MS Model on/off
- `GET /api/v1/settings` - Get current toggle states

## Agents

### Custom Agent

A lightweight agent implementation with SQLite database storage. Suitable for local deployments and simple use cases.

- **Database**: SQLite
- **Location**: `custom_agent/`

### Microsoft Agent

Enterprise-grade agent implementation with Azure Cosmos DB backend. Designed for scalable, cloud-based deployments.

- **Database**: Azure Cosmos DB
- **Location**: `microsoft_agent/`

## Technology Stack

### Frontend
- React 18
- TypeScript 5
- Material-UI 5
- Vite 5

### Backend
- FastAPI 0.135
- Pydantic 2.12
- Uvicorn 0.41
- Azure Cosmos SDK (optional)
- Azure AI Content Safety (REST API - Prompt Shields)
- PyPDF2 (PDF text extraction)

## Available Scripts

### Backend
```bash
python server/main.py          # Run the server
python -m pytest              # Run tests (if configured)
```

### Frontend
```bash
npm run dev                    # Start development server
npm run build                  # Build for production
npm run preview               # Preview production build
```

## Features

- Modern chat interface with Material-UI
- Message and PDF file submission
- Agent response system
- RESTful API with versioning (/api/v1)
- CORS enabled for frontend integration
- Type-safe frontend with TypeScript
- Dual backend agent options (Custom/Microsoft)

## Security Features

### Prompt Shield (Azure AI Content Safety)

Detects prompt injection attacks in both user messages and uploaded PDF documents using Azure AI Content Safety's Prompt Shields API.

**How it works:**
1. Toggle "Prompt Shield" on in the UI header
2. When a message is sent, the backend calls the Azure Content Safety REST API (`text:shieldPrompt`)
3. Both the user's text message and any uploaded PDF content are analyzed
4. If a prompt injection attack is detected, the message is blocked and a warning is shown in the chat
5. If no attack is detected, the message proceeds normally to the agent

**What it detects:**
- User Prompt Attacks — direct prompt injection in the user's message
- Document Attacks (XPIA) — indirect prompt injection embedded in uploaded PDFs

### Purview Shield (Planned)

Toggle available in the UI, implementation pending. Will integrate with Microsoft Purview for data governance and DLP.

### MS Model Toggle

Toggle to switch between custom and Microsoft agent implementations.

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `CONTENT_SAFETY_ENDPOINT` | Azure AI Content Safety endpoint URL | Yes (for Prompt Shield) |
| `CONTENT_SAFETY_KEY` | Azure AI Content Safety API key | Yes (for Prompt Shield) |
| `COSMOS_ENDPOINT` | Azure Cosmos DB endpoint | Optional |
| `COSMOS_KEY` | Azure Cosmos DB key | Optional |

## Development Notes

- The frontend is configured with proxy to the backend at `http://localhost:8000`
- PDF file validation is enforced on the backend
- Python 3.11+ required (3.13 supported with updated dependencies)
- Virtual environment must be activated before running Python commands
- The `.env` file is gitignored — each developer must create their own with Azure credentials

## License

See LICENSE file for details. 
