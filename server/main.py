"""FastAPI Server"""

import uvicorn
from typing import Optional
from fastapi import FastAPI, APIRouter, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from utils.validation import validate_file_extension
from services.agent_service import agent_service
from services.extractor_service import extractor_service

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
    agent_response: Optional[str] = None
    file_name: Optional[str] = None
    extracted_candidate: Optional[dict] = None
    candidate_id: Optional[int] = None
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


@router.post("/settings/toggle-foundry-model")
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

    Processing logic:
    - If file is uploaded: Extract candidate data and save to database (extractor_service)
    - If only message: Process through AI agent (agent_service)
    - If both file and message: Extract candidate first, then process message

    Args:
        message: Optional text message
        file: Optional PDF file

    Returns:
        MessageResponse with success status and appropriate response data
    """
    if not message and not file:
        raise HTTPException(
            status_code=400, detail="Either message or file must be provided"
        )

    # Prepare user message
    user_message_content = message.strip() if message else "File uploaded"
    extracted_data = None
    candidate_id = None

    # Process file extraction if file is provided
    if file:
        is_valid, error_message = validate_file_extension(file)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_message)

        # Extract candidate data from PDF
        extraction_result = extractor_service.extract_candidate(
            file_obj=file,
            use_microsoft_model=settings["ms_model_enabled"]
        )

        if extraction_result["success"]:
            extracted_data = extraction_result["candidate_data"]
            candidate_id = extraction_result["candidate_id"]
        else:
            raise HTTPException(
                status_code=400,
                detail=f"PDF extraction failed: {extraction_result['error']}"
            )

    # Process message through agent if message content provided
    agent_response = None
    if message:
        agent_response = agent_service.get_response(
            user_message=user_message_content,
            use_microsoft_model=settings["ms_model_enabled"],
            content_safety_enabled=settings["content_safety_enabled"],
        )

    return MessageResponse(
        success=True,
        message="Message/file processed successfully",
        user_message=user_message_content,
        agent_response=agent_response,
        file_name=file.filename if file else None,
        extracted_candidate=extracted_data,
        candidate_id=candidate_id,
    )


app.include_router(router)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
