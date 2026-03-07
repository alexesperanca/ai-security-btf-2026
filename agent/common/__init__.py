"""Custom Agent Module

This module contains the AI Hiring agent for candidate extraction and evaluation.
Includes PDF extraction, candidate parsing, and intelligent scoring against positions.
"""

from .scoring.scorer import Scorer, scorer

__all__ = [
    "Scorer",
    "scorer",
]
