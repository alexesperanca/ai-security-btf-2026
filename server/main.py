"""FastAPI Server"""

import uvicorn
from typing import Optional
from fastapi import FastAPI, APIRouter, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from utils.validation import validate_file_extension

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


@router.get("/response")
async def get_response():
    """
    Get a dummy response from the agent.

    This is a placeholder endpoint that returns a dummy agent response.
    In a real scenario, this would process the message and return an actual response.

    Returns:
        dict with the agent's response
    """
    return {
        "success": True,
        "response": "This is an interesting message. I'm processing your input...",
        "agent": "AI Security Agent",
    }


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
        "enabled": settings["content_safety_enabled"]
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
        "enabled": settings["ms_model_enabled"]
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
        "ms_model_enabled": settings["ms_model_enabled"]
    }



@router.post("/message", response_model=MessageResponse)
async def receive_message(
    message: Optional[str] = Form(None), file: Optional[UploadFile] = File(None)
):
    """
    Receive a text message and optionally a PDF document.

    Args:
        message: Optional text message
        file: Optional PDF file

    Returns:
        MessageResponse with success status and message content
    """
    if not message and not file:
        raise HTTPException(
            status_code=400, detail="Either message or file must be provided"
        )

    if file:
        is_valid, error_message = validate_file_extension(file)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_message)

    response_data = {
        "message_content": message or "File only submission",
        "has_file": file is not None,
        "file_name": file.filename if file else None,
        "file_size": file.size if file else None,
    }

    return MessageResponse(
        success=True,
        message="Message and file received successfully",
        data=response_data,
    )


app.include_router(router)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
