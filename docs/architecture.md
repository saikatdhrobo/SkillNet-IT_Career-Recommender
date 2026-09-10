# SkillNet Architecture

SkillNet follows a modular Service-Oriented Architecture (SOA) via Flask, structured across three major intelligence layers: ML Pipeline, Recommendation Engine, and Resume Intelligence.

## Data Flow Diagram

```mermaid
graph TD
    User([User]) --> |Interacts| Frontend(Jinja2 Templates)
    Frontend --> |POST /predict| FlaskAPI(Flask Controller)
    Frontend --> |POST /analyze_resume| FlaskAPI
    
    subgraph Core Intelligence
        FlaskAPI --> MLService(ML Service)
        MLService <--> JoblibArtifacts[(Trained Model & Encoder)]
        FlaskAPI --> RecEngine(Recommendation Engine)
        RecEngine <--> CareerMetadata[(Career Skill Specs)]
        FlaskAPI --> ResumeAnalyzer(Resume Analyzer)
        ResumeAnalyzer --> ResumeExtractor(Skill Extractor)
        ResumeAnalyzer --> RecEngine
    end

    subgraph Roadmap Intelligence
        FlaskAPI --> RoadmapEngine(Personalized Roadmap Service)
        RoadmapEngine <--> RoadmapData[(Static DAG JSONs)]
    end
    
    RecEngine --> |Match & Readiness Scores| Frontend
    ResumeAnalyzer --> |ATS Score & Missing Skills| Frontend
    RoadmapEngine --> |Locked/Recommended Stages| Frontend
```

## Layer Breakdown

### 1. Presentation Layer (Frontend)
- Built with HTML, CSS, and Jinja2 templates.
- **Key Modules**: 
  - `result.html`: Displays ML predictions, deterministic fit scores, and priority skill gaps.
  - `personalized_roadmap.html`: Renders the output of the Roadmap Service, locking advanced skills until foundational skills are met.
  - `analyze_resume_result.html`: Visualizes the heuristic ATS score, extracted skills with evidence, and matched alternative careers.

### 2. Controller Layer (Flask API)
- Standard Flask Blueprints route traffic logically:
  - `main.py`: Static pages.
  - `prediction.py`: Bridges the user's explicit skill inputs with the ML models.
  - `resume.py`: Bridges resume text with the extraction algorithms and PDF generation.
  - `roadmap.py`: Exposes static and personalized learning paths.

### 3. Service Layer (Core Intelligence)
- **`MLService`**: Loads the Phase 1 optimized, leakage-free `sklearn.Pipeline` (StandardScaler, SelectKBest, RandomForestClassifier). Wraps predictions in safe try-catch blocks.
- **`RecommendationEngine`**: Synthesizes the raw probabilities from `MLService` with its own deterministic `CareerMetadata`. It computes `readiness_score`, `career_fit_score`, and explicitly calculates missing foundations (skill gaps).
- **`PersonalizedRoadmapService`**: Processes standard JSON roadmaps using a DAG-based approach. It evaluates the user's profile against stage prerequisites to determine if a skill should be `COMPLETED`, `RECOMMENDED`, or `LOCKED`.
- **`ResumeAnalyzer` & `ResumeExtractor`**: Deterministically mines unstructured text for primary IT skills, tracks evidence strings, handles ATS scoring heuristics, and forwards the synthesized profile to the `RecommendationEngine`.
