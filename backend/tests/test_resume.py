import pytest
from backend.app.schemas.resume import ParsedResume
from backend.app.services.resume_extractor import resume_extractor
from backend.app.services.resume_analyzer import resume_analyzer
from resume_builder import ResumeGenerator

def test_resume_xss_prevention():
    """Verify that malicious script tags in the resume fields are escaped in the generated HTML."""
    malicious_data = {
        "name": "<script>alert('xss')</script> John Doe",
        "summary": "<img src=x onerror=alert('xss')>",
        "experience": "<b>Hacked</b>",
        "skills": "Python\nJava", # test newline conversion
    }
    
    generator = ResumeGenerator()
    html = generator.generate_html(malicious_data)
    
    # Scripts should be escaped
    assert "<script>" not in html
    assert "&lt;script&gt;" in html
    
    # Image tags should be escaped
    assert "<img" not in html
    assert "&lt;img" in html
    
    # Newlines should be converted to <br>
    assert "Python<br>Java" in html

def test_pdf_generation_success():
    """Verify that xhtml2pdf generates a valid PDF buffer (magic number %PDF-)."""
    user_data = {
        "name": "Jane Doe",
        "summary": "Data Scientist with 5 years experience."
    }
    generator = ResumeGenerator()
    pdf_buffer = generator.generate_buffer(user_data)
    
    # Check if the buffer starts with the PDF magic number
    pdf_buffer.seek(0)
    magic = pdf_buffer.read(5)
    assert magic == b"%PDF-"

def test_resume_skill_extraction():
    """Test the deterministic skill extractor against keywords."""
    resume = ParsedResume(
        name="Test", email="test@test.com", phone="",
        summary="I am a software engineer.",
        experience="Built a REST API using Python and deployed to AWS.",
        education="",
        skills="Java, Spring, Docker",
        projects=""
    )
    
    extracted = resume_extractor.extract_skills(resume)
    skill_names = [s.skill_name for s in extracted]
    
    # python -> Programming Skills
    assert "Programming Skills" in skill_names
    # AWS, Docker -> Distributed Computing Systems
    assert "Distributed Computing Systems" in skill_names
    # software engineer -> Software Engineering
    assert "Software Engineering" in skill_names
    
    # Confidence check
    prog_skill = next(s for s in extracted if s.skill_name == "Programming Skills")
    assert prog_skill.confidence in ["MEDIUM", "HIGH"] # Found in Experience (Medium) or Skills (High) depending on keyword matches

def test_resume_analyzer_ats_scoring(app):
    """Verify ATS scoring and missing skills analysis works deterministically."""
    resume = ParsedResume(
        name="Empty Resume", email="", phone="",
        summary="Just starting out.",
        experience="None yet.",
        education="High school",
        skills="None",
        projects=""
    )
    
    with app.app_context():
        # With a target of Data Scientist, this empty resume should score very low and list gaps.
        analysis = resume_analyzer.analyze_resume(resume, target_career="Data Scientist")
        
        assert analysis.ats_score < 40 # Poor section lengths, no evidence, no coverage
        assert "Programming Skills" in analysis.missing_skills
        assert "Data Science" in analysis.missing_skills
        assert len(analysis.recommendations) > 0
        assert any("Consider adding a 'Projects' section" in r for r in analysis.recommendations)

def test_analyze_resume_api(client):
    """Test the /analyze_resume JSON endpoint."""
    payload = {
        "name": "Jane Doe",
        "summary": "Passionate data analyst.",
        "skills": "Python, SQL, Machine Learning",
        "target_career": "Data Scientist"
    }
    
    response = client.post('/analyze_resume', json=payload)
    assert response.status_code == 200
    
    data = response.get_json()
    assert "ats_score" in data
    assert "missing_skills" in data
    assert "extracted_skills" in data
    
    skills = [s['skill_name'] for s in data['extracted_skills']]
    assert "Programming Skills" in skills # from Python
    assert "Database Fundamentals" in skills # from SQL
    assert "AI ML" in skills # from Machine Learning
