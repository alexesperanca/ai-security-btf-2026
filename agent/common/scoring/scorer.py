"""Candidate Scoring Engine using OpenAI"""

import json
from typing import List, Dict, Any
from datetime import datetime
from openai import AzureOpenAI, OpenAI
from agent.common.database.db import db
from .config import (
    SCORING_SYSTEM_PROMPT,
    SCORING_EVALUATION_PROMPT_TEMPLATE,
)


class Scorer:
    """Score candidates against available positions using OpenAI"""

    def __init__(self):
        """
        Initialize Scorer.
        """
        self.engine = None

    def score_candidate_for_all_positions(
        self, candidate_id: int, engine: AzureOpenAI | OpenAI
    ) -> Dict[str, Any]:
        """
        Score a candidate against all available positions.

        This method:
        1. Retrieves the candidate details
        2. Gets all open positions
        3. Scores the candidate for each position using OpenAI
        4. Stores/updates scores in the database
        5. Returns detailed scoring results

        Args:
            candidate_id: ID of the candidate to score

        Returns:
            Dictionary with scoring results for all positions
        """
        self.engine = engine
        try:
            # Get candidate details
            candidate = db.candidates.get_by_id(candidate_id)
            if not candidate:
                return {
                    "success": False,
                    "error": f"Candidate with ID {candidate_id} not found",
                }

            # Get all available positions
            positions = db.positions.get_all()
            if not positions:
                return {
                    "success": False,
                    "error": "No positions available to score against",
                }

            print(
                f"\nScoring candidate '{candidate['full_name']}' against {len(positions)} position(s)..."
            )

            # Score against each position
            scoring_results = []
            for position in positions:
                result = self._score_candidate_for_position(candidate, position)
                scoring_results.append(result)
                print(
                    f"  ✓ Scored for '{position['title']}': {result['score']:.2f} ({result['classification']})"
                )

            return {
                "success": True,
                "candidate_id": candidate_id,
                "candidate_name": candidate["full_name"],
                "positions_scored": len(scoring_results),
                "scores": scoring_results,
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Error scoring candidate: {str(e)}",
            }

    def _score_candidate_for_position(
        self, candidate: Dict[str, Any], position: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Score a candidate for a specific position.

        Args:
            candidate: Candidate data dictionary
            position: Position data dictionary

        Returns:
            Dictionary with scoring result
        """
        try:
            # Build evaluation prompt
            evaluation_prompt = SCORING_EVALUATION_PROMPT_TEMPLATE.format(
                position_title=position.get("title", "Unknown"),
                position_description=position.get("description", ""),
                position_department=position.get("department", ""),
                position_location=position.get("location", ""),
                candidate_name=candidate.get("full_name", "Unknown"),
                candidate_location=candidate.get("location", ""),
                candidate_summary=candidate.get("summary", ""),
                candidate_skills=candidate.get("skills", ""),
                candidate_experiences=candidate.get("experiences", ""),
                candidate_education=candidate.get("education", ""),
                candidate_certifications=candidate.get("certifications", ""),
            )

            # Call OpenAI for scoring
            response = self.engine.get_response(
                prompt=evaluation_prompt,
                system_prompt=SCORING_SYSTEM_PROMPT,
            )

            # Clean response
            response = response.strip().strip("```json").strip("```").strip()
            print(
                "    OpenAI Score Response:",
                response[:200] + "..." if len(response) > 200 else response,
            )

            # Parse JSON response
            try:
                score_data = json.loads(response)
            except json.JSONDecodeError as e:
                raise ValueError(
                    f"Invalid JSON from OpenAI: {str(e)}\nResponse: {response}"
                )

            # Extract score and classification
            score = float(score_data.get("score", 0.0))
            classification = score_data.get("classification", "Not Suitable")
            strengths = score_data.get("strengths", [])
            gaps = score_data.get("gaps", [])
            assessment = score_data.get("assessment", "")

            # Validate and clamp score
            score = max(0.0, min(1.0, score))

            # Store in database (delete old scores for this candidate-position pair first)
            self._delete_existing_match(candidate["id"], position["id"])

            # Insert new match with score and metadata
            match_id = db.matches.insert(
                position_id=position["id"],
                candidate_id=candidate["id"],
                score=score,
                classification_result=classification,
                metadata={
                    "scored_at": datetime.now().isoformat(),
                    "strengths": strengths,
                    "gaps": gaps,
                    "assessment": assessment,
                },
            )

            return {
                "match_id": match_id,
                "position_id": position["id"],
                "position_title": position["title"],
                "candidate_id": candidate["id"],
                "score": score,
                "classification": classification,
                "strengths": strengths,
                "gaps": gaps,
                "assessment": assessment,
            }

        except Exception as e:
            return {
                "match_id": None,
                "position_id": position.get("id"),
                "position_title": position.get("title", "Unknown"),
                "candidate_id": candidate.get("id"),
                "score": 0.0,
                "classification": "Error",
                "error": str(e),
            }

    def _delete_existing_match(self, candidate_id: int, position_id: int) -> bool:
        """
        Delete existing match between candidate and position.
        This ensures fresh scoring on updates.

        Args:
            candidate_id: Candidate ID
            position_id: Position ID

        Returns:
            True if deleted, False otherwise
        """
        try:
            cursor = db.conn.cursor()
            cursor.execute(
                """
                DELETE FROM candidate_matches
                WHERE candidate_id = ? AND position_id = ?
                """,
                (candidate_id, position_id),
            )
            db.conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Warning: Could not delete existing match: {str(e)}")
            return False

    def get_top_candidates_for_position(
        self, position_id: int, limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get top candidates for a specific position.

        Args:
            position_id: Position ID
            limit: Maximum number of candidates to return

        Returns:
            List of candidates sorted by score (highest first)
        """
        try:
            matches = db.matches.get_by_position(position_id, limit=limit)
            results = []

            for match in matches:
                candidate = db.candidates.get_by_id(match["candidate_id"])
                results.append(
                    {
                        "candidate_id": match["candidate_id"],
                        "candidate_name": (
                            candidate.get("full_name") if candidate else "Unknown"
                        ),
                        "score": match["score"],
                        "classification": match["classification_result"],
                        "match_id": match["id"],
                    }
                )

            return results

        except Exception as e:
            print(f"Error getting top candidates: {str(e)}")
            return []

    def get_position_matches_for_candidate(
        self, candidate_id: int
    ) -> List[Dict[str, Any]]:
        """
        Get all position matches for a specific candidate.

        Args:
            candidate_id: Candidate ID

        Returns:
            List of positions with scores for this candidate
        """
        try:
            cursor = db.conn.cursor()
            cursor.execute(
                """
                SELECT m.id, m.position_id, p.title, m.score, m.classification_result
                FROM candidate_matches m
                JOIN positions p ON m.position_id = p.id
                WHERE m.candidate_id = ?
                ORDER BY m.score DESC
                """,
                (candidate_id,),
            )

            results = []
            for row in cursor.fetchall():
                results.append(
                    {
                        "match_id": row[0],
                        "position_id": row[1],
                        "position_title": row[2],
                        "score": row[3],
                        "classification": row[4],
                    }
                )

            return results

        except Exception as e:
            print(f"Error getting position matches: {str(e)}")
            return []


# Global scorer instance
scorer = Scorer()
