"""Extractor service for handling PDF extraction and candidate data parsing"""

import os
import sys
from typing import Optional, Dict, Any
from pathlib import Path

# Add parent directory to path to import custom_agent
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from custom_agent.agent.extractor import Extractor


class ExtractorService:
    """Service to manage PDF extraction and candidate data processing"""

    def __init__(self):
        """Initialize the extractor service"""
        self.extractor = None
        self._initialize_extractor()

    def _initialize_extractor(self):
        """Initialize Extractor with API key"""
        try:
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                print("WARNING: OPENAI_API_KEY not set. Extractor may not work.")
                return

            self.extractor = Extractor(api_key=api_key)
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
        Extract candidate data using Microsoft model.

        Currently a placeholder. Replace with actual MS model integration.

        Args:
            file_obj: FastAPI UploadFile object

        Returns:
            Dictionary with extraction result
        """
        return {
            "success": False,
            "error": "Microsoft model extraction not yet implemented",
            "candidate_id": None,
            "candidate_data": None,
        }

    def extract_candidate(
        self,
        file_obj,
        use_microsoft_model: bool = False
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
