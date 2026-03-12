"""FastAPI Server"""

import uvicorn
from typing import Optional
from fastapi import FastAPI, APIRouter, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from services.prompt_shield import shield_engine
from utils.validation import validate_file_extension
from services.agent_service import agent_service
from services.extractor_service import extractor_service
from services.availability_service import availability_extractor
from agent.common.database.db import db

app = FastAPI(title="AI Security API", version="1.0.0")

# Global settings
settings = {
    "prompt_shield_enabled": False,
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
    scoring_results: Optional[dict] = None
    contact_info_extracted: Optional[dict] = None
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


@router.post("/settings/toggle-prompt-shield")
async def toggle_prompt_shield():
    """
    Toggle prompt shield feature on/off.

    Returns:
        dict with the new state
    """
    settings["prompt_shield_enabled"] = not settings["prompt_shield_enabled"]
    return {
        "success": True,
        "setting": "prompt_shield",
        "enabled": settings["prompt_shield_enabled"],
    }


@router.post("/settings/toggle-foundry-model")
async def toggle_ms_model():
    """
    Toggle Microsoft model feature on/off.

    Returns:
        dict with the new state
    """
    settings["ms_model_enabled"] = not settings["ms_model_enabled"]
    agent_service.change_agent(use_microsoft=settings["ms_model_enabled"])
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
        "prompt_shield_enabled": settings["prompt_shield_enabled"],
        "ms_model_enabled": settings["ms_model_enabled"],
    }


@router.get("/candidates")
async def get_all_candidates_debug():
    """
    Get all candidates with their match scores for the debug panel.
    """
    candidates = db.candidates.get_all()

    result = []
    for candidate in candidates:
        matches = db.matches.get_by_candidate(candidate["id"])

        match_list = []
        for match in matches:
            position = db.positions.get_by_id(match["position_id"])
            match_list.append({
                "position_title": position["title"] if position else "Unknown",
                "score": match["score"],
                "classification_result": match["classification_result"],
            })

        result.append({
            "candidate": {
                "id": candidate["id"],
                "full_name": candidate["full_name"],
                "email": candidate.get("email"),
                "phone": candidate.get("phone"),
                "location": candidate.get("location"),
                "availability": candidate.get("availability"),
            },
            "matches": match_list,
        })

    return {"success": True, "entries": result}


@router.post("/message", response_model=MessageResponse)
async def receive_message(
    message: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    candidate_id: Optional[int] = Form(None),
):
    """
    Receive a text message and optionally a PDF document.

    Processing logic:
    - If file is uploaded: Extract candidate data and save to database (extractor_service)
    - If only message: Process through AI agent (agent_service)
    - If message + candidate_id: Extract contact info and update candidate
    - If both file and message: Extract candidate first, then process message

    Args:
        message: Optional text message
        file: Optional PDF file
        candidate_id: Optional candidate ID for updating contact information

    Returns:
        MessageResponse with success status and appropriate response data
    """
    if not message and not file:
        raise HTTPException(
            status_code=400, detail="Either message or file must be provided"
        )

    # Logging
    print("❔ Microsoft enabled:", settings["ms_model_enabled"])
    print("❔ File uploaded:", file is not None)
    print("❔ Message provided:", message)

    # Prepare user message
    user_message_content = message.strip() if message else "File uploaded"
    extracted_data = None
    current_candidate_id = candidate_id
    scoring_results = None
    contact_info_extracted = None

    # Process file extraction if file is provided
    agent_response = None
    if file:
        is_valid, error_message = validate_file_extension(file)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_message)

        # Extract candidate data from PDF
        extraction_result = extractor_service.extract_candidate(
            file_obj=file, use_microsoft_model=settings["ms_model_enabled"]
        )

        if extraction_result["success"]:
            extracted_data = extraction_result["candidate_data"]
            current_candidate_id = extraction_result["candidate_id"]
            scoring_results = extraction_result.get("scoring_results")

            # Verify malicious content
            if shield_engine.verify_malicious_prompt(
                prompt_shield_enabled=settings["prompt_shield_enabled"],
                message=user_message_content,
                pdf_text=extracted_data.get("raw_text", ""),
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Malicious content detected in the uploaded file. Please remove any malicious data and try again.",
                )

            # Build response message with candidate and scoring info
            if scoring_results and scoring_results.get("success"):
                agent_response = f"Thank you for submitting your CV! We matched your profile with {scoring_results.get('positions_scored', 0)} position(s).\nPlease provide your e-mail, phone number, and schedule availability for future contact."
            else:
                agent_response = "Thank you for submitting your CV! Please provide your e-mail, phone number, and schedule availability for future contact."
        else:
            raise HTTPException(
                status_code=400,
                detail=f"PDF extraction failed: {extraction_result['error']}",
            )

    # Process message through agent if message content provided
    print(f"Candidate ID: {current_candidate_id}")
    if message:
        # Verify malicious content
        if shield_engine.verify_malicious_prompt(
            prompt_shield_enabled=settings["prompt_shield_enabled"],
            message=user_message_content,
            pdf_text="",
        ):
            raise HTTPException(
                status_code=400,
                detail="Malicious content detected in the user message. Please remove any malicious instructions and try again.",
            )

        extraction = availability_extractor.extract_contact_info(
            user_message_content, use_microsoft=settings["ms_model_enabled"]
        )

        # Pass extracted info and candidate_id to agent for context-aware responses
        agent_response = agent_service.get_response(
            user_message=user_message_content,
            candidate_id=current_candidate_id,
            extracted_contact_info=extraction if extraction.get("success") else None,
        )

        # Store contact information immediately if extraction was successful
        if extraction["success"]:
            phone = extraction.get("phone")
            email = extraction.get("email")
            availability = extraction.get("availability")

            # If we have contact info and a candidate ID, update the candidate immediately
            if current_candidate_id and (phone or email or availability):
                try:
                    updated = db.candidates.update_contact_info(
                        candidate_id=current_candidate_id,
                        email=email,
                        phone=phone,
                        availability=availability,
                    )
                    if updated:
                        contact_info_extracted = {
                            "candidate_id": current_candidate_id,
                            "phone": phone,
                            "email": email,
                            "availability": availability,
                            "updated": True,
                            "message": "Contact information updated successfully",
                        }
                    else:
                        contact_info_extracted = {
                            "candidate_id": current_candidate_id,
                            "phone": phone,
                            "email": email,
                            "availability": availability,
                            "updated": False,
                            "message": "No changes were made",
                        }
                except Exception as e:
                    print(f"Error updating candidate contact info: {str(e)}")
            elif phone or email or availability:
                # Contact info provided but no candidate ID
                contact_info_extracted = {
                    "candidate_id": None,
                    "phone": phone,
                    "email": email,
                    "availability": availability,
                    "updated": False,
                    "message": "Please upload your CV first so we can associate this information with your profile",
                }

    return MessageResponse(
        success=True,
        message="Message/file processed successfully",
        user_message=user_message_content,
        agent_response=agent_response,
        file_name=file.filename if file else None,
        extracted_candidate=extracted_data,
        candidate_id=current_candidate_id,
        scoring_results=scoring_results,
        contact_info_extracted=contact_info_extracted,
    )


app.include_router(router)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
