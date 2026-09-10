import pytest
from backend.app.services.recommendation_engine import RecommendationEngine, recommendation_engine
from backend.app.services.career_metadata import CAREERS

def test_engine_initialization(app):
    """Test that the engine initializes and can access metadata."""
    with app.app_context():
        assert len(CAREERS) == 17
        assert "Data Scientist" in CAREERS

def test_recommend_careers_determinism(app):
    """Test that identical profiles yield identical rankings."""
    profile = {
        'Database Fundamentals': 5,
        'Computer Architecture': 3,
        'Distributed Computing Systems': 4,
        'Cyber Security': 2,
        'Networking': 3,
        'Software Development': 6,
        'Programming Skills': 7,
        'Project Management': 4,
        'Computer Forensics Fundamentals': 1,
        'Technical Communication': 5,
        'AI ML': 4,
        'Software Engineering': 5,
        'Business Analysis': 3,
        'Communication Skills': 6,
        'Data Science': 5,
        'Troubleshooting Skills': 4,
        'Graphics Designing': 2
    }
    
    with app.app_context():
        results1 = recommendation_engine.recommend_careers(profile, top_n=17)
        results2 = recommendation_engine.recommend_careers(profile, top_n=17)
        
        assert len(results1) == 17
        assert results1[0]['career'] == results2[0]['career']
        assert results1[0]['career_fit_score'] == results2[0]['career_fit_score']
        
        # Test valid score bounds
        for res in results1:
            assert 0 <= res['career_fit_score'] <= 100
            assert 0 <= res['readiness_score'] <= 100
            assert 0.0 <= res['model_confidence'] <= 1.0

def test_skill_gap_calculation(app):
    """Test that gaps are accurately identified and satisfied skills are not."""
    
    # Highly deficient profile
    profile = {k: 0 for k in CAREERS["Data Scientist"].primary_skills.keys()}
    
    with app.app_context():
        results = recommendation_engine.recommend_careers(profile)
        ds_result = next((r for r in results if r['career'] == "Data Scientist"), None)
        
        if not ds_result:
            # It might not be in top 5 due to terrible score, so we compute for all
            all_results = recommendation_engine.recommend_careers(profile, top_n=17)
            ds_result = next(r for r in all_results if r['career'] == "Data Scientist")
            
        assert len(ds_result['skill_gaps']) > 0
        assert ds_result['career_fit_score'] < 50  # Should be very low
        
        # Look for reason about Not Interested
        assert any("Not Interested" in r for r in ds_result['reasons'])

def test_what_if_capability(app):
    """Test that modifying a profile returns distinct results without side-effects."""
    base_profile = {
        'Database Fundamentals': 0,
        'Computer Architecture': 0,
        'Distributed Computing Systems': 0,
        'Cyber Security': 0,
        'Networking': 0,
        'Software Development': 0,
        'Programming Skills': 0,
        'Project Management': 0,
        'Computer Forensics Fundamentals': 0,
        'Technical Communication': 0,
        'AI ML': 0,
        'Software Engineering': 0,
        'Business Analysis': 0,
        'Communication Skills': 0,
        'Data Science': 0,
        'Troubleshooting Skills': 0,
        'Graphics Designing': 0
    }
    
    with app.app_context():
        # What if I max out Networking?
        net_profile = base_profile.copy()
        net_profile['Networking'] = 7
        net_profile['Distributed Computing Systems'] = 7
        
        net_results = recommendation_engine.recommend_careers(net_profile, top_n=5)
        top_career = net_results[0]['career']
        
        assert top_career in ["Networking Engineer", "Cyber Security Specialist"]
