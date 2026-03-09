"""Azure Document Intelligence extractor for PDF processing"""

import json
import tempfile
import os
from typing import Optional, Dict, Any
from pathlib import Path

from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential


class AzureDocumentIntelligenceExtractor:
    """Extract candidate information from PDF files using Azure Document Intelligence"""

    def __init__(self):
        """Initialize Azure Document Intelligence client"""
        self.endpoint = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT")
        self.api_key = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_KEY")

        if not self.endpoint or not self.api_key:
            raise ValueError(
                "Azure Document Intelligence endpoint and key must be set in environment variables"
            )

        self.client = DocumentIntelligenceClient(
            endpoint=self.endpoint, credential=AzureKeyCredential(self.api_key)
        )

    def extract_text_and_structure(self, pdf_file_path: str) -> Dict[str, Any]:
        """
        Extract text and structured data from PDF using Azure Document Intelligence.

        Args:
            pdf_file_path: Path to PDF file

        Returns:
            Dictionary with extracted text and raw Azure response
        """
        try:
            with open(pdf_file_path, "rb") as pdf_file:
                # Read file content
                file_content = pdf_file.read()
                
                # Use analyze_document with prebuilt model
                poller = self.client.begin_analyze_document(
                    model_id="prebuilt-document", 
                    body=file_content
                )
                result = poller.result()

            # Extract full text
            full_text = ""
            if result.content:
                full_text = result.content

            return {"raw_text": full_text, "azure_result": result}

        except Exception as e:
            raise Exception(f"Error extracting from PDF with Azure: {str(e)}")

    def parse_azure_response(
        self, azure_result: Any, raw_text: str
    ) -> Dict[str, Any]:
        """
        Parse Azure Document Intelligence response into candidate data structure.

        Args:
            azure_result: Azure API response object
            raw_text: Full extracted text from document

        Returns:
            Dictionary with candidate information
        """
        candidate_data = {
            "full_name": "",
            "email": "",
            "phone": "",
            "location": "",
            "summary": "",
            "skills": "",
            "experiences": "",
            "education": "",
            "certifications": "",
        }

        try:
            # Extract key-value pairs from Azure response
            if hasattr(azure_result, "key_value_pairs") and azure_result.key_value_pairs:
                kv_map = {}
                for pair in azure_result.key_value_pairs:
                    if pair.key and pair.value:
                        key = pair.key.content.lower()
                        value = pair.value.content
                        kv_map[key] = value

                # Map Azure extracted fields to candidate schema
                for azure_key, candidate_key in {
                    "name": "full_name",
                    "full name": "full_name",
                    "email": "email",
                    "phone": "phone",
                    "location": "location",
                    "summary": "summary",
                    "objective": "summary",
                    "skills": "skills",
                    "experience": "experiences",
                    "education": "education",
                    "certifications": "certifications",
                }.items():
                    if azure_key in kv_map and not candidate_data[candidate_key]:
                        candidate_data[candidate_key] = kv_map[azure_key]

            # Fill in any missing fields by parsing raw text
            if not candidate_data["full_name"] and raw_text:
                lines = raw_text.split("\n")
                if lines:
                    candidate_data["full_name"] = lines[0][:100]

            # Extract email if not found in key-value pairs
            if not candidate_data["email"] and raw_text:
                import re

                email_match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", raw_text)
                if email_match:
                    candidate_data["email"] = email_match.group()

            # Extract phone if not found in key-value pairs
            if not candidate_data["phone"] and raw_text:
                import re

                phone_match = re.search(
                    r"(?:\+?1[-.\s]?)?\(?(\d{3})\)?[-.\s]?(\d{3})[-.\s]?(\d{4})",
                    raw_text,
                )
                if phone_match:
                    candidate_data["phone"] = phone_match.group()

            return candidate_data

        except Exception as e:
            print(f"Warning: Error parsing Azure response: {str(e)}")
            return candidate_data

    def process_pdf_to_database(
        self, pdf_file_path: str, auto_save: bool = True, auto_score: bool = True
    ) -> Dict[str, Any]:
        """
        Complete pipeline: Extract with Azure → Parse → Store in database → Score against positions.

        Args:
            pdf_file_path: Path to PDF file
            auto_save: Whether to automatically save to database
            auto_score: Whether to automatically score against available positions

        Returns:
            Dictionary with extraction result, candidate ID, and scoring results if applicable
        """
        try:
            from agent.common.database.db import db
            from agent.common.scoring.scorer import scorer

            # Step 1: Extract from Azure
            extraction_result = self.extract_text_and_structure(pdf_file_path)
            raw_text = extraction_result["raw_text"]
            azure_result = extraction_result["azure_result"]

            if not raw_text:
                raise ValueError("No text could be extracted from PDF")

            # Step 2: Parse Azure response
            candidate_data = self.parse_azure_response(azure_result, raw_text)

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
                        # For Azure model, we need an OpenAI client for scoring
                        # Import here to avoid circular imports
                        from agent.custom_agent.agent.openai_client import OpenAIClient

                        openai_client = OpenAIClient()
                        scoring_results = scorer.score_candidate_for_all_positions(
                            candidate_id, openai_client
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
            azure_document_intelligence_extractor = (
                AzureDocumentIntelligenceExtractor()
            )
            print("✓ Azure Document Intelligence Extractor initialized successfully")
        except Exception as e:
            print(f"WARNING: Azure Document Intelligence not configured: {str(e)}")
    return azure_document_intelligence_extractor
