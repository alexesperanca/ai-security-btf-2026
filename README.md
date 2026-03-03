# AI Security BTF 2026

Repository demonstrating Microsoft capabilities in AI Security for the BTF 2026 seminary.

## Overview

This project is a full-stack application featuring a React TypeScript frontend, FastAPI backend, and dual agent implementations for security analysis. The application provides a chat interface where users can submit messages and PDF documents for processing.

## Project Structure

```
ai-security-btf-2026/
├── webapp/              # React + TypeScript + MaterialUI frontend
├── server/              # FastAPI backend (Python 3.11)
├── custom_agent/        # Custom agent with SQLite database
├── microsoft_agent/      # Microsoft agent with Azure Cosmos DB
├── requirements.txt     # Python dependencies
└── venv/               # Python virtual environment (create this)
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

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the server**:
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
- `POST /api/v1/message` - Submit message and/or PDF file
- `GET /api/v1/response` - Get agent response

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
- FastAPI 0.109
- Pydantic 2.6
- Uvicorn 0.27
- Azure Cosmos SDK (optional)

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

- ✅ Modern chat interface with Material-UI
- ✅ Message and PDF file submission
- ✅ Agent response system
- ✅ RESTful API with versioning (/api/v1)
- ✅ CORS enabled for frontend integration
- ✅ Type-safe frontend with TypeScript
- ✅ Dual backend agent options (Custom/Microsoft)

## Development Notes

- The frontend is configured with proxy to the backend at `http://localhost:8000`
- PDF file validation is enforced on the backend
- All endpoints require Python 3.11+
- Virtual environment must be activated before running Python commands

## License

See LICENSE file for details. 
