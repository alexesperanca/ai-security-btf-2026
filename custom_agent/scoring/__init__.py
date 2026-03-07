"""Candidate Scoring Module

This module provides intelligent candidate-to-position matching using OpenAI.
It evaluates each candidate against all available positions and stores the scores
in the database for easy retrieval and ranking.
"""

from .scorer import Scorer, scorer

__all__ = [
    "Scorer",
    "scorer",
]
