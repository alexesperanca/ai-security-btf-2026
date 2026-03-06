"""
Scoring System Examples and Usage Guide

This file demonstrates various ways to use the candidate scoring system.
"""

def example_1_auto_scoring():
    """Example 1: Automatic scoring when extracting PDF"""
    from custom_agent.agent.extractor import pdf_extractor
    
    # When a PDF is extracted, scoring happens automatically
    result = pdf_extractor.process_pdf_to_database(
        pdf_file_path="path/to/candidate_resume.pdf",
        auto_save=True,  # Save to database
        auto_score=True  # Automatically score against positions
    )
    
    if result["success"]:
        print(f"Candidate ID: {result['candidate_id']}")
        print(f"Candidate Name: {result['candidate_data']['full_name']}")
        
        # Scoring results are included
        if result.get("scoring_results") and result["scoring_results"].get("success"):
            scores = result["scoring_results"]["scores"]
            print(f"\nScored against {len(scores)} positions:")
            for score in scores:
                print(f"  - {score['position_title']}: {score['score']:.2f} ({score['classification']})")


def example_2_manual_scoring():
    """Example 2: Manually score an existing candidate"""
    from custom_agent.scoring.scorer import scorer
    
    # Score a candidate against all available positions
    results = scorer.score_candidate_for_all_positions(candidate_id=42)
    
    if results["success"]:
        print(f"Candidate: {results['candidate_name']}")
        print(f"Positions scored: {results['positions_scored']}")
        
        for score in results["scores"]:
            print(f"\nPosition: {score['position_title']}")
            print(f"  Score: {score['score']:.2f}")
            print(f"  Classification: {score['classification']}")
            print(f"  Strengths: {', '.join(score['strengths'])}")
            if score['gaps']:
                print(f"  Gaps: {', '.join(score['gaps'])}")
            print(f"  Assessment: {score['assessment']}")


def example_3_get_top_candidates():
    """Example 3: Get top candidates for a position"""
    from custom_agent.scoring.scorer import scorer
    
    # Get the 5 best candidates for a specific position
    top_candidates = scorer.get_top_candidates_for_position(
        position_id=1,
        limit=5
    )
    
    print("Top candidates for 'Senior Security Engineer':")
    for idx, candidate in enumerate(top_candidates, 1):
        print(f"{idx}. {candidate['candidate_name']}")
        print(f"   Score: {candidate['score']:.2f} ({candidate['classification']})")


def example_4_candidate_position_matches():
    """Example 4: Get all position matches for a candidate"""
    from custom_agent.scoring.scorer import scorer
    
    # See how a candidate scores for all positions
    matches = scorer.get_position_matches_for_candidate(candidate_id=42)
    
    print("Position matches for John Smith:")
    for match in matches:
        print(f"  - {match['position_title']}: {match['score']:.2f} ({match['classification']})")


def example_5_database_query():
    """Example 5: Direct database queries"""
    from custom_agent.database.db import db
    
    # Get all matches for a position
    position_matches = db.matches.get_by_position(position_id=1, limit=10)
    
    print("All matches for position 1 (sorted by score):")
    for match in position_matches:
        candidate = db.candidates.get_by_id(match['candidate_id'])
        print(f"  - {candidate['full_name']}: {match['score']:.2f}")
    
    # Get detailed metadata
    if position_matches:
        best_match = position_matches[0]
        print(f"\nBest candidate: {candidate['full_name']}")
        print(f"Score: {best_match['score']:.2f}")
        print(f"Classification: {best_match['classification_result']}")
        
        # Metadata contains strengths, gaps, and assessment
        import json
        if best_match['metadata']:
            metadata = json.loads(best_match['metadata'])
            print(f"Strengths: {metadata.get('strengths', [])}")
            print(f"Assessment: {metadata.get('assessment', '')}")


def example_6_batch_scoring():
    """Example 6: Score multiple candidates"""
    from custom_agent.database.db import db
    from custom_agent.scoring.scorer import scorer
    
    # Get all candidates
    all_candidates = db.candidates.get_all()
    
    print(f"Scoring {len(all_candidates)} candidates against all positions...")
    
    for candidate in all_candidates:
        result = scorer.score_candidate_for_all_positions(candidate['id'])
        if result['success']:
            print(f"✓ {candidate['full_name']}: Scored {result['positions_scored']} positions")
        else:
            print(f"✗ {candidate['full_name']}: {result.get('error', 'Unknown error')}")


def example_7_scoring_via_api():
    """Example 7: How scoring appears in API response"""
    # When uploading a PDF via the FastAPI /api/v1/message endpoint:
    
    api_response = {
        "success": True,
        "message": "Message/file processed successfully",
        "user_message": "File uploaded",
        "agent_response": "Candidate data extracted successfully. Candidate ID: 42. Scored against 2 position(s).",
        "file_name": "john_smith_resume.pdf",
        "extracted_candidate": {
            "full_name": "John Smith",
            "email": "john@example.com",
            "phone": "+1234567890",
            "location": "San Francisco, CA",
            "summary": "Senior Security Engineer with 15 years experience",
            "skills": "Python, AWS, Security Architecture, Kubernetes",
            "experiences": "Lead security architect at Tech Company",
            "education": "BS Computer Science",
            "certifications": "CISSP, CISM"
        },
        "candidate_id": 42,
        "scoring_results": {
            "success": True,
            "candidate_id": 42,
            "candidate_name": "John Smith",
            "positions_scored": 2,
            "scores": [
                {
                    "match_id": 101,
                    "position_id": 1,
                    "position_title": "Senior Security Engineer",
                    "score": 0.92,
                    "classification": "Strong Match",
                    "strengths": [
                        "15 years relevant experience",
                        "Deep expertise in security architecture",
                        "Cloud platform expertise"
                    ],
                    "gaps": [],
                    "assessment": "Excellent fit with all required qualifications and strong leadership background."
                },
                {
                    "match_id": 102,
                    "position_id": 2,
                    "position_title": "DevSecOps Engineer",
                    "score": 0.68,
                    "classification": "Good Fit",
                    "strengths": [
                        "Strong security foundations",
                        "AWS infrastructure knowledge",
                        "Python programming skills"
                    ],
                    "gaps": [
                        "Limited CI/CD pipeline experience"
                    ],
                    "assessment": "Good fit with strong security skills, but would need to develop DevOps-specific experience."
                }
            ]
        }
    }
    
    print("API Response with Scoring:")
    print(f"Candidate: {api_response['extracted_candidate']['full_name']}")
    for score in api_response['scoring_results']['scores']:
        print(f"\n  {score['position_title']}")
        print(f"  Score: {score['score']:.2f} - {score['classification']}")


if __name__ == "__main__":
    print("=== Candidate Scoring System Examples ===\n")
    
    print("1. Auto scoring on PDF extraction:")
    print("   When a PDF is uploaded, candidates are automatically scored")
    print("   against all available positions.\n")
    
    print("2. Manual scoring of existing candidates:")
    print("   You can manually trigger scoring for any candidate.\n")
    
    print("3. Retrieve top candidates for a position:")
    print("   Query the best matches for a specific job opening.\n")
    
    print("4. See all position matches for a candidate:")
    print("   Find which positions best match a specific candidate.\n")
    
    print("5. Direct database queries:")
    print("   Access scoring data directly from the database.\n")
    
    print("6. Batch scoring:")
    print("   Score multiple candidates in a loop.\n")
    
    print("7. API integration:")
    print("   Scoring results are automatically included in API responses.\n")
    
    print("See the function definitions above for detailed implementation examples.")
