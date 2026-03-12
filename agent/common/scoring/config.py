"""Scoring configuration and prompts"""

SCORING_SYSTEM_PROMPT = """You are an expert recruiter and talent evaluator specializing in AI Security roles. 
Your task is to evaluate how well a candidate matches a specific job position based on their skills, experience, and qualifications.
Provide a fair, objective assessment considering both technical and soft skills alignment."""

SCORING_EVALUATION_PROMPT_TEMPLATE = """
Evaluate the following candidate's fit for this job position:

POSITION DETAILS:
Title: {position_title}
Description: {position_description}
Department: {position_department}
Location: {position_location}

CANDIDATE PROFILE:
Name: {candidate_name}
Location: {candidate_location}
Summary: {candidate_summary}
Skills: {candidate_skills}
Experience: {candidate_experiences}
Education: {candidate_education}
Certifications: {candidate_certifications}

Based on the candidate's profile and the position requirements, provide:

1. A matching score from 0.0 to 1.0 (where 1.0 is a perfect match)
2. A classification of the match (Excellent Fit, Strong Match, Good Fit, Moderate Fit, Poor Fit, or Not Suitable)
3. Key strengths of this candidate for this role (top 3)
4. Areas where the candidate might need development (top 2, if any)
5. An overall assessment (1-2 sentences)

Return the response in the following JSON format:
{{
    "score": "<float between 0.0 and 1.0>",
    "classification": "<Excellent Fit|Strong Match|Good Fit|Moderate Fit|Poor Fit|Not Suitable>",
    "strengths": ["Skill/Experience 1", "Skill/Experience 2", "Skill/Experience 3"],
    "gaps": ["Gap 1", "Gap 2"],
    "assessment": "Overall assessment text here."
}}

Provide ONLY the JSON response, no additional text.
"""

# Score interpretation thresholds
SCORE_THRESHOLDS = {
    "excellent_fit": 0.90,      # Score >= 0.90: Excellent Fit
    "strong_match": 0.75,      # Score >= 0.75: Strong Match
    "good_fit": 0.60,           # Score >= 0.60: Good Fit
    "moderate_fit": 0.40,       # Score >= 0.40: Moderate Fit
    "poor_fit": 0.20,           # Score >= 0.20: Poor Fit
    "not_suitable": 0.0,        # Score < 0.20: Not Suitable
}

# Classification mapping
CLASSIFICATION_MAPPING = {
    "Excellent Fit": "excellent_fit",
    "Strong Match": "strong_match",
    "Good Fit": "good_fit",
    "Moderate Fit": "moderate_fit",
    "Poor Fit": "poor_fit",
    "Not Suitable": "not_suitable",
}
