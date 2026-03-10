# Candidate Scoring System

## Overview

The scoring system evaluates each candidate against all available positions using OpenAI's language models. It provides intelligent matching capabilities that automatically run whenever a new candidate is extracted from a PDF file.

## Architecture

### Components

1. **scorer.py** - Main scoring engine
   - `Scorer` class: Orchestrates the scoring process
   - Uses OpenAI API to evaluate candidate-position fit
   - Stores scores in the database with detailed metadata

2. **config.py** - Scoring configuration
   - System prompts for OpenAI
   - Evaluation templates
   - Score thresholds and classifications

3. **Integration Points**
   - `extractor.py`: Automatically triggers scoring after candidate extraction
   - `main.py`: Returns scoring results in API response
   - `database/models/match.py`: Stores scoring results

## Workflow

### When a PDF is Uploaded:

```
1. PDF File Uploaded
   ↓
2. Extract Text (PyMuPDF)
   ↓
3. Parse to Structured JSON (OpenAI)
   ↓
4. Save/Update Candidate in Database
   ↓
5. Score Candidate Against All Positions (NEW)
   ├─ For each available position:
   │  ├─ Build evaluation prompt with candidate & position details
   │  ├─ Call OpenAI to score match
   │  ├─ Parse response (score 0-1, classification, strengths, gaps)
   │  └─ Store in database
   ├─ Return scoring results
   ↓
6. Return extraction + scoring results to client
```

## Scoring Process

For each candidate-position pair, the system:

1. **Gathers Information**
   - Candidate: name, location, summary, skills, experience, education, certifications
   - Position: title, description, department, location

2. **Evaluates Using OpenAI**
   - Prompts GPT-3.5-turbo to assess fit
   - Requests structured scoring with:
     - **Score**: 0.0 to 1.0 (0 = no fit, 1 = perfect match)
     - **Classification**: Strong Match, Good Fit, Moderate Fit, Poor Fit, or Not Suitable
     - **Strengths**: Top 3 candidate strengths for this role
     - **Gaps**: Top 2 areas needing development
     - **Assessment**: Brief narrative evaluation

3. **Stores Results**
   - Saves to `candidate_matches` table
   - Includes timestamp and detailed metadata
   - Overwrites previous scores (ensures fresh evaluation on updates)

## Classification Thresholds

| Classification | Score Range | Use Case |
|---|---|---|
| Strong Match | 0.75-1.0 | Excellent fit, highly recommended |
| Good Fit | 0.60-0.75 | Well-qualified, suitable candidate |
| Moderate Fit | 0.40-0.60 | Has relevant skills, could work with support |
| Poor Fit | 0.20-0.40 | Some relevant experience but limited fit |
| Not Suitable | 0.0-0.20 | Lacks required qualifications |

## Key Features

### Automatic Scoring
- Triggered automatically when candidate is extracted from PDF
- No additional API call needed
- Runs asynchronously after database save

### Update Handling
- When an existing candidate is updated, old scores are replaced
- Fresh evaluation maintains accuracy
- Prevents stale matching data

### Duplicate Detection Integration
- Works seamlessly with email/phone-based duplicate detection
- Updated candidates get re-scored against positions
- Maintains data consistency

## API Response Example

```json
{
  "success": true,
  "message": "Message/file processed successfully",
  "candidate_id": 42,
  "extracted_candidate": {
    "full_name": "John Smith",
    "email": "john@example.com",
    "skills": "Python, Security, AWS",
    ...
  },
  "scoring_results": {
    "success": true,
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
          "15 years security experience",
          "AWS and cloud expertise",
          "Leadership experience"
        ],
        "gaps": [],
        "assessment": "Excellent fit with extensive relevant experience..."
      },
      {
        "match_id": 102,
        "position_id": 2,
        "position_title": "DevSecOps Engineer",
        "score": 0.68,
        "classification": "Good Fit",
        "strengths": [...],
        "gaps": ["Limited container orchestration experience"],
        "assessment": "..."
      }
    ]
  }
}
```

## Database Schema

Scoring data is stored in the `candidate_matches` table:

```sql
CREATE TABLE candidate_matches (
  id INTEGER PRIMARY KEY,
  position_id INTEGER,           -- Position being evaluated
  candidate_id INTEGER,          -- Candidate being evaluated  
  score REAL,                    -- Numeric score (0.0-1.0)
  classification_result VARCHAR, -- Strong Match, Good Fit, etc.
  metadata TEXT,                 -- JSON with strengths, gaps, assessment
  created_at TIMESTAMP,
  updated_at TIMESTAMP,
  FOREIGN KEY (position_id),
  FOREIGN KEY (candidate_id)
)
```

## Usage in Code

### Auto-Scoring (Default)
```python
# Scoring happens automatically
result = extractor.process_pdf_to_database(
    pdf_path,
    auto_save=True,
    auto_score=True  # Default
)
# result["scoring_results"] contains scores
```

### Manual Scoring
```python
from custom_agent.scoring.scorer import scorer

# Score a candidate against all positions
results = scorer.score_candidate_for_all_positions(candidate_id=42)

# Get top candidates for a position
top_candidates = scorer.get_top_candidates_for_position(position_id=1, limit=10)

# Get all position matches for a candidate
candidate_matches = scorer.get_position_matches_for_candidate(candidate_id=42)
```

## Configuration

Edit `config.py` to customize:

- **SCORING_SYSTEM_PROMPT**: Modify the system instruction for OpenAI
- **SCORING_EVALUATION_PROMPT_TEMPLATE**: Change the evaluation criteria
- **SCORE_THRESHOLDS**: Adjust classification boundaries
- **CLASSIFICATION_MAPPING**: Map score ranges to labels

## Performance Considerations

- **API Calls**: Each candidate-position pair triggers one OpenAI API call
- **Database**: Scores are indexed on `position_id` and `candidate_id` for fast queries
- **Scaling**: For N candidates and M positions, requires N×M OpenAI API calls per update

Example costs:
- 10 candidates × 2 positions = 20 API calls (~$0.05)
- 100 candidates × 5 positions = 500 API calls (~$1.25)

## Future Enhancements

- [ ] Batch scoring for multiple candidates
- [ ] Asynchronous scoring with task queue (Redis/Celery)
- [ ] Weighted scoring models with configurable criteria
- [ ] Machine learning model for faster scoring
- [ ] Score caching and incremental updates
- [ ] Alternative scoring backends (custom models, Microsoft)

---

For more information on the database schema, see [database/models/match.py](../database/models/match.py).
