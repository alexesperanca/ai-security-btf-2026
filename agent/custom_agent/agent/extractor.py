"""PDF extraction and processing service"""

import json
import tempfile
import fitz
from typing import Optional, Dict, Any
from pathlib import Path

from .openai_client import OpenAIClient
from agent.common.database.db import db
from agent.common.scoring.scorer import scorer


class Extractor:
    """Extract candidate information from PDF files"""

    def __init__(self):
        """
        Initialize PDF extractor.

        Args:
            api_key: OpenAI API key (optional)
        """
        self.openai = OpenAIClient()

    def extract_text_from_pdf(self, pdf_file_path: str) -> str:
        """
        Extract text from PDF using PyMuPDF (fitz).

        Args:
            pdf_file_path: Path to PDF file

        Returns:
            Extracted text from PDF
        """
        try:
            extracted_text = ""

            # Open PDF document
            pdf_document = fitz.open(pdf_file_path)

            # Extract text from each page
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                text = page.get_text()
                extracted_text += text + "\n"

            # Close document
            pdf_document.close()

            return extracted_text.strip()
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")

    def parse_candidate_json(self, text: str) -> Dict[str, Any]:
        """
        Use OpenAI to parse extracted text into structured JSON.

        Args:
            text: Extracted text from PDF

        Returns:
            Dictionary with candidate information
        """
        extraction_prompt = f"""
        Extract candidate information from the following text and return as JSON.
        Fill in all available fields. Leave empty strings if not found.
        
        Required JSON structure:
        {{
            "full_name": "string",
            "email": "string",
            "phone": "string",
            "location": "string",
            "summary": "string",
            "skills": "comma-separated list",
            "experiences": "string",
            "education": "string",
            "certifications": "comma-separated list"
        }}
        
        Text to parse:
        {text}
        
        Return ONLY valid JSON, nothing else.
        """

        system_prompt = (
            "You are a data extraction expert. Extract candidate information from text "
            "and return valid JSON. Be precise and extract only information that is clearly present."
        )

        response = self.openai.get_response(
            prompt=extraction_prompt, system_prompt=system_prompt
        )
        response = response.strip().strip("```json").strip("```")
        print("OpenAI Extraction Response:", response)

        # Parse JSON response
        try:
            candidate_data = json.loads(response)
            # If the LLM returns an array, take the first element
            if isinstance(candidate_data, list):
                candidate_data = candidate_data[0]
            return candidate_data
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON from OpenAI: {str(e)}")

    def process_pdf_to_database(
        self, pdf_file_path: str, auto_save: bool = True, auto_score: bool = True
    ) -> Dict[str, Any]:
        """
        Complete pipeline: Extract text → Parse JSON → Store in database → Score against positions.

        Args:
            pdf_file_path: Path to PDF file
            auto_save: Whether to automatically save to database
            auto_score: Whether to automatically score against available positions

        Returns:
            Dictionary with extraction result, candidate ID, and scoring results if applicable
        """
        try:
            # Step 1: Extract text from PDF
            raw_text = self.extract_text_from_pdf(pdf_file_path)

            if not raw_text:
                raise ValueError("No text could be extracted from PDF")

            # Step 2: Parse to JSON
            candidate_data = self.parse_candidate_json(raw_text)

            # Step 3: Save to database if requested
            candidate_id = None
            is_update = False
            scoring_results = None

            if auto_save:
                try:
                    candidate_id, is_update = db.candidates.insert_or_update(
                        full_name=candidate_data.get("full_name", "Unknown"),
                        raw_text=raw_text,
                        email=candidate_data.get("email"),
                        phone=candidate_data.get("phone"),
                        location=candidate_data.get("location"),
                        summary=candidate_data.get("summary"),
                        skills=candidate_data.get("skills"),
                        experiences=candidate_data.get("experiences"),
                        education=candidate_data.get("education"),
                        certifications=candidate_data.get("certifications"),
                    )

                    # Step 4: Score candidate against all positions if requested
                    if auto_score and candidate_id:
                        scoring_results = scorer.score_candidate_for_all_positions(
                            candidate_id, self.openai
                        )

                except Exception as e:
                    raise Exception(f"Error saving to database: {str(e)}")

            return {
                "success": True,
                "candidate_id": candidate_id,
                "is_update": is_update,
                "raw_text": raw_text,
                "candidate_data": candidate_data,
                "scoring_results": scoring_results,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "candidate_id": None,
            }

    def process_pdf_file(self, file_obj, auto_save: bool = True) -> Dict[str, Any]:
        """
        Process PDF from file object (for FastAPI upload).

        Args:
            file_obj: File-like object from FastAPI upload
            auto_save: Whether to automatically save to database

        Returns:
            Dictionary with extraction result
        """
        # Save uploaded file to temporary location
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp_file:
            content = file_obj.file.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name

        try:
            result = self.process_pdf_to_database(tmp_path, auto_save=auto_save)
            return result
        finally:
            # Clean up temp file
            Path(tmp_path).unlink(missing_ok=True)


# Global PDF extractor instance
pdf_extractor = Extractor()
