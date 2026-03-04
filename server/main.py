"""FastAPI Server"""

import uvicorn
from typing import Optional
from fastapi import FastAPI, APIRouter, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from utils.validation import validate_file_extension
from services.agent_service import agent_service

app = FastAPI(title="AI Security API", version="1.0.0")

# Global settings
settings = {
    "content_safety_enabled": False,
    "ms_model_enabled": False,
}

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create API v1 router
router = APIRouter(prefix="/api/v1", tags=["v1"])


class Item(BaseModel):
    """Item model"""

    name: str
    description: Optional[str] = None


class MessageResponse(BaseModel):
    """Message response model"""

    success: bool
    message: str
    user_message: str
    agent_response: str
    file_name: Optional[str] = None
    data: Optional[dict] = None


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "AI Security API Running"}


@router.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


@router.post("/items")
async def create_item(item: Item):
    """Create a new item"""
    return {"id": 1, **item.model_dump()}


@router.get("/items")
async def get_items():
    """Get all items"""
    return {"items": []}


@router.post("/settings/toggle-content-safety")
async def toggle_content_safety():
    """
    Toggle content safety feature on/off.

    Returns:
        dict with the new state
    """
    settings["content_safety_enabled"] = not settings["content_safety_enabled"]
    return {
        "success": True,
        "setting": "content_safety",
        "enabled": settings["content_safety_enabled"],
    }


@router.post("/settings/toggle-ms-model")
async def toggle_ms_model():
    """
    Toggle Microsoft model feature on/off.

    Returns:
        dict with the new state
    """
    settings["ms_model_enabled"] = not settings["ms_model_enabled"]
    return {
        "success": True,
        "setting": "ms_model",
        "enabled": settings["ms_model_enabled"],
    }


@router.get("/settings")
async def get_settings():
    """
    Get current settings.

    Returns:
        dict with all current settings
    """
    return {
        "success": True,
        "content_safety_enabled": settings["content_safety_enabled"],
        "ms_model_enabled": settings["ms_model_enabled"],
    }


@router.post("/message", response_model=MessageResponse)
async def receive_message(
    message: Optional[str] = Form(None), file: Optional[UploadFile] = File(None)
):
    """
    Receive a text message and optionally a PDF document.

    Processes the message through the appropriate AI agent based on settings:
    - If ms_model_enabled is False: Uses CustomAgent (OpenAI)
    - If ms_model_enabled is True: Uses Microsoft Model

    Args:
        message: Optional text message
        file: Optional PDF file

    Returns:
        MessageResponse with success status, user message, and agent response
    """
    if not message and not file:
        raise HTTPException(
            status_code=400, detail="Either message or file must be provided"
        )

    if file:
        is_valid, error_message = validate_file_extension(file)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_message)

    # Prepare user message
    user_message_content = message.strip() if message else "File uploaded"

    # Get agent response based on settings
    agent_response = agent_service.get_response(
        user_message=user_message_content,
        use_microsoft_model=settings["ms_model_enabled"],
        content_safety_enabled=settings["content_safety_enabled"],
    )

    return MessageResponse(
        success=True,
        message="Message processed successfully",
        user_message=user_message_content,
        agent_response=agent_response,
        file_name=file.filename if file else None,
    )


app.include_router(router)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
