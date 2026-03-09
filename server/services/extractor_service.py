"""Extractor service for handling PDF extraction and candidate data parsing"""

import sys
from typing import Dict, Any
from pathlib import Path

# Add parent directory to path to import custom_agent
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from agent.custom_agent.agent.extractor import Extractor
from agent.microsoft_agent.agent.azure_document_intelligence_extractor import (
    get_azure_extractor,
)


class ExtractorService:
    """Service to manage PDF extraction and candidate data processing"""

    def __init__(self):
        """Initialize the extractor service"""
        self.extractor = None
        self._initialize_extractor()

    def _initialize_extractor(self):
        """Initialize Extractor with API key"""
        try:
            self.extractor = Extractor()
            print("✓ PDF Extractor initialized successfully")
        except Exception as e:
            print(f"ERROR initializing Extractor: {str(e)}")
            self.extractor = None

    def extract_from_custom_agent(self, file_obj) -> Dict[str, Any]:
        """
        Extract candidate data using CustomAgent (OpenAI).

        Args:
            file_obj: FastAPI UploadFile object

        Returns:
            Dictionary with extraction result and candidate data
        """
        if not self.extractor:
            return {
                "success": False,
                "error": "Extractor not available. Please configure OPENAI_API_KEY.",
                "candidate_id": None,
                "candidate_data": None,
            }

        try:
            result = self.extractor.process_pdf_file(file_obj, auto_save=True)
            return result
        except Exception as e:
            print(f"Error in CustomAgent extraction: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "candidate_id": None,
                "candidate_data": None,
            }

    def extract_from_microsoft_model(self, file_obj) -> Dict[str, Any]:
        """
        Extract candidate data using Microsoft's Azure Document Intelligence.

        Args:
            file_obj: FastAPI UploadFile object

        Returns:
            Dictionary with extraction result and candidate data
        """
        azure_extractor = get_azure_extractor()

        if not azure_extractor:
            return {
                "success": False,
                "error": "Azure Document Intelligence not configured. Please set AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT and AZURE_DOCUMENT_INTELLIGENCE_KEY environment variables.",
                "candidate_id": None,
                "candidate_data": None,
            }

        try:
            result = azure_extractor.process_pdf_file(file_obj, auto_save=True)
            return result
        except Exception as e:
            print(f"Error in Microsoft model extraction: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "candidate_id": None,
                "candidate_data": None,
            }

    def extract_candidate(
        self, file_obj, use_microsoft_model: bool = False
    ) -> Dict[str, Any]:
        """
        Route extraction request to appropriate extractor based on settings.

        Args:
            file_obj: FastAPI UploadFile object
            use_microsoft_model: If True, use MS Model; if False, use CustomAgent

        Returns:
            Dictionary with extraction success status and candidate data
        """
        if use_microsoft_model:
            result = self.extract_from_microsoft_model(file_obj)
        else:
            result = self.extract_from_custom_agent(file_obj)

        return result


# Global extractor service instance
extractor_service = ExtractorService()
