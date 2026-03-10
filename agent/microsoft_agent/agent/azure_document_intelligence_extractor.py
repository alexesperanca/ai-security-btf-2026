"""Azure Document Intelligence extractor for PDF processing"""

import json
import tempfile
import os
from typing import Dict, Any
from pathlib import Path

from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential

from agent.microsoft_agent.agent.azure_foundry_client import AzureFoundryClient
from agent.common.database.db import db
from agent.common.scoring.scorer import scorer


class AzureDocumentIntelligenceExtractor:
    """Extract candidate information from PDF files using Azure Document Intelligence and Azure Foundry Client"""

    def __init__(self):
        """Initialize Azure Document Intelligence client and Azure Foundry Client"""
        self.endpoint = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT")
        self.api_key = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_KEY")

        if not self.endpoint or not self.api_key:
            raise ValueError(
                "Azure Document Intelligence endpoint and key must be set in environment variables"
            )

        self.doc_intelligence_client = DocumentIntelligenceClient(
            endpoint=self.endpoint, credential=AzureKeyCredential(self.api_key)
        )
        self.azure_foundry = AzureFoundryClient()

    def extract_text_from_pdf(self, pdf_file_path: str) -> str:
        """
        Extract text from PDF using Azure Document Intelligence.

        Args:
            pdf_file_path: Path to PDF file

        Returns:
            Extracted text from PDF
        """
        try:
            with open(pdf_file_path, "rb") as pdf_file:
                # Read file content
                file_content = pdf_file.read()

                # Use analyze_document with prebuilt-read model
                poller = self.doc_intelligence_client.begin_analyze_document(
                    model_id="prebuilt-read", body=file_content
                )
                result = poller.result()

            # Extract full text
            full_text = ""
            if result.content:
                full_text = result.content

            return full_text.strip()

        except Exception as e:
            raise Exception(f"Error extracting text from PDF with Azure Document Intelligence: {str(e)}")

    def parse_candidate_json(self, text: str) -> Dict[str, Any]:
        """
        Use Azure Foundry Client to parse extracted text into structured JSON.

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

        response = self.azure_foundry.get_response(
            prompt=extraction_prompt, system_prompt=system_prompt
        )
        response = response.strip().strip("```json").strip("```")
        print("Azure Foundry Extraction Response:", response)

        # Parse JSON response
        try:
            candidate_data = json.loads(response)
            return candidate_data
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON from Azure Foundry: {str(e)}")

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

            # Step 2: Parse to JSON using Azure Foundry
            candidate_data = self.parse_candidate_json(raw_text)

            # Step 3: Save to database if requested
            candidate_id = None
            is_update = False
            scoring_results = None

            print(f"Extracted candidate data from Azure Foundry: {candidate_data}")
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
                        azure_foundry_client = AzureFoundryClient()
                        scoring_results = scorer.score_candidate_for_all_positions(
                            candidate_id, azure_foundry_client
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


# Global Azure Document Intelligence extractor instance
azure_document_intelligence_extractor = None


def get_azure_extractor():
    """
    Get or create the Azure Document Intelligence extractor instance.

    Returns:
        AzureDocumentIntelligenceExtractor instance or None if not configured
    """
    global azure_document_intelligence_extractor
    if azure_document_intelligence_extractor is None:
        try:
            azure_document_intelligence_extractor = AzureDocumentIntelligenceExtractor()
            print("✓ Azure Document Intelligence Extractor initialized successfully")
        except Exception as e:
            print(f"WARNING: Azure Document Intelligence not configured: {str(e)}")
    return azure_document_intelligence_extractor
