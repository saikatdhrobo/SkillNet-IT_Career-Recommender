# SkillNet: AI-Powered IT Career Intelligence Platform

SkillNet is an end-to-end IT career intelligence platform designed to bridge the gap between technical skills, career aspirations, and actionable learning paths. Using a deterministic Machine Learning pipeline combined with heuristic intelligence algorithms, SkillNet evaluates a user's skills, predicts optimal career matches, identifies skill gaps, and generates personalized learning roadmaps.

## 🌟 Key Features

1. **Intelligent Career Recommendation**: Uses a trained Random Forest Classifier to map a 17-dimensional skill profile to the most suitable IT careers.
2. **Deterministic Career Fit & Readiness Scoring**: Complements ML probabilities with a heuristic Fit Score and Readiness Score to provide explainable matching.
3. **Personalized Roadmaps**: Dynamically generates learning roadmaps based on prerequisite DAGs (Directed Acyclic Graphs). It locks advanced skills until foundational prerequisites (e.g., Python before Machine Learning) are met.
4. **Resume Intelligence (ATS-Style Analysis)**: Analyzes unstructured resume text, extracts core skills with evidence tracking, and scores the resume against a target career.
5. **Secure PDF Generation**: Safely generates professional PDF resumes from user input, fully protected against HTML/XSS injection payloads using `markupsafe` and `xhtml2pdf`.

## 🏗️ Architecture

SkillNet is built on a modular Service-Oriented Architecture (SOA) using Flask.

- **Frontend**: Jinja2 Templates, HTML, CSS, Vanilla JS.
- **Backend API**: Flask (Python).
- **ML Pipeline**: Scikit-Learn (Random Forest, SelectKBest, StandardScaler).
- **Domain Layer**: Pydantic/Dataclass schemas for strict typing (ParsedResume, PersonalizedRoadmap).
- **Security**: XSS Escaping (`markupsafe`), strictly sandboxed PDF generation.

Please see `docs/architecture.md` for detailed data flows.

## 🧠 Recommendation Methodology

SkillNet does **not** rely on a black-box AI. It provides decision support using explainable metrics:
- **ML Confidence**: The raw probability output of the underlying Random Forest model.
- **Career Fit Score**: A deterministic percentage measuring how closely the user's top skills align with the target career's mandatory metadata requirements.
- **Readiness Score**: A blended heuristic metric factoring in technical proficiency and explicit career interests.

*Disclaimer: Recommendations are decision support tools, not guaranteed indicators of career success.*

## 🚀 Installation & Local Development

### Prerequisites
- Python 3.10+
- Docker (optional, for containerized deployment)

### Setup
1. Clone the repository:
   ```bash
   git clone https://github.com/saikatdhrobo/SkillNet-IT_Career-Recommender.git
   cd SkillNet-IT_Career-Recommender
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   ```bash
   cp backend/.env.example .env
   # Edit .env to set a secure SECRET_KEY
   ```

4. Run the development server:
   ```bash
   python backend/run.py
   ```
   The application will be available at `http://127.0.0.1:5000`.

## 🐳 Docker Deployment

To run SkillNet in a production-ready Docker container:

```bash
docker build -t skillnet-app .
docker run -p 5000:5000 skillnet-app
```

## 🧪 Testing

SkillNet includes a comprehensive Pytest suite validating ML inference, API endpoints, deterministic roadmap generation, and XSS security.

```bash
python -m pytest backend/tests/ -v
```

## 🧠 Model Retraining

The pre-trained Random Forest pipeline is serialized in `model/career_recommender_pipeline.joblib`. If you need to reproduce the model or train it on new data, use `training.py`. 

Because the original proprietary dataset is not tracked in version control, you must provide the path to your dataset explicitly:
```bash
python training.py --dataset path/to/your/dataset.csv
```
The dataset must map the exact 17 feature names defined in the script to career roles.

## 📚 Limitations & Future Work
- **Resume Extraction**: Currently relies on a deterministic keyword-mapping heuristic. Highly obscure or newly released tools may not be recognized without falling back to a Large Language Model (LLM).
- **ATS Score**: The ATS score provided is heuristic and educational. It does not guarantee passing real-world enterprise Applicant Tracking Systems (e.g., Workday, Taleo).
- **Future Integration**: Potential integration with live job-market APIs (e.g., LinkedIn, Indeed) to provide real-time salary and demand metrics.

---
*Developed as a portfolio showcase for Advanced Agentic Coding.*