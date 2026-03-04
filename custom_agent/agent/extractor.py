"""Information extraction utility"""
import json
import re
from typing import Dict, Any, List, Optional


class InformationExtractor:
    """Extract structured information from text responses"""

    @staticmethod
    def extract_json(text: str) -> Optional[Dict[str, Any]]:
        """
        Extract JSON from text response.
        
        Args:
            text: Response text that may contain JSON
            
        Returns:
            Parsed JSON dict or None if no valid JSON found
        """
        try:
            # Look for JSON block
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except (json.JSONDecodeError, AttributeError):
            pass
        return None

    @staticmethod
    def extract_sections(text: str, delimiter: str = "\n\n") -> List[str]:
        """
        Split text into sections.
        
        Args:
            text: Response text
            delimiter: Section delimiter (default: double newline)
            
        Returns:
            List of text sections
        """
        return [section.strip() for section in text.split(delimiter) if section.strip()]

    @staticmethod
    def extract_bullets(text: str) -> List[str]:
        """
        Extract bullet points from text.
        
        Args:
            text: Response text
            
        Returns:
            List of bullet points
        """
        bullets = re.findall(r'^\s*[-•*]\s+(.+)$', text, re.MULTILINE)
        return bullets if bullets else []

    @staticmethod
    def extract_keywords(text: str, min_length: int = 3) -> List[str]:
        """
        Extract key phrases (capitalized words).
        
        Args:
            text: Response text
            min_length: Minimum word length (default: 3)
            
        Returns:
            List of keywords
        """
        words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
        return [w for w in words if len(w) >= min_length]

    @staticmethod
    def to_dict(text: str) -> Dict[str, Any]:
        """
        Convert response to dict with multiple extraction methods.
        
        Args:
            text: Response text
            
        Returns:
            Dict with different extraction results
        """
        return {
            "raw": text,
            "sections": InformationExtractor.extract_sections(text),
            "bullets": InformationExtractor.extract_bullets(text),
            "keywords": InformationExtractor.extract_keywords(text),
            "json": InformationExtractor.extract_json(text),
        }
