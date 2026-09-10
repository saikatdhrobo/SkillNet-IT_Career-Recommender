import pytest
from backend.app.services.personalized_roadmap_service import personalized_roadmap_service
from backend.app.services.skill_graph import calculate_topological_depths
from backend.app.schemas.roadmap import RoadmapStageStatus

def test_skill_graph_no_cycles():
    """Verify the skill prerequisites graph has no infinite cycles."""
    depths = calculate_topological_depths()
    assert isinstance(depths, dict)
    assert len(depths) > 0

def test_different_profiles_different_roadmaps(app):
    """Test that two different users get distinct stage statuses for the same career."""
    advanced_user = {
        'Programming Skills': 7,
        'Data Science': 7,
        'Database Fundamentals': 7,
        'AI ML': 7
    }
    
    beginner_user = {
        'Programming Skills': 1,
        'Data Science': 0,
        'Database Fundamentals': 1,
        'AI ML': 0
    }
    
    with app.app_context():
        # Both aiming for AI ML Specialist
        advanced_roadmap = personalized_roadmap_service.generate_roadmap("AI ML Specialist", advanced_user)
        beginner_roadmap = personalized_roadmap_service.generate_roadmap("AI ML Specialist", beginner_user)
        
        adv_prog_stage = next(s for s in advanced_roadmap.stages if s.skill == "Programming Skills")
        beg_prog_stage = next(s for s in beginner_roadmap.stages if s.skill == "Programming Skills")
        
        # Advanced user should have it COMPLETED
        assert adv_prog_stage.status == RoadmapStageStatus.COMPLETED
        # Beginner user should have it RECOMMENDED
        assert beg_prog_stage.status == RoadmapStageStatus.RECOMMENDED

def test_prerequisite_locking(app):
    """Test that advanced skills are locked if foundations are missing."""
    user = {
        'Programming Skills': 1, # Missing foundation
        'Data Science': 2,       # Missing foundation
        'AI ML': 2               # Advanced target
    }
    
    with app.app_context():
        roadmap = personalized_roadmap_service.generate_roadmap("AI ML Specialist", user)
        
        aiml_stage = next(s for s in roadmap.stages if s.skill == "AI ML")
        prog_stage = next(s for s in roadmap.stages if s.skill == "Programming Skills")
        
        # Programming is recommended because it's a foundation
        assert prog_stage.status == RoadmapStageStatus.RECOMMENDED
        # AI ML is locked because Programming (and Data Science) are not satisfied
        assert aiml_stage.status == RoadmapStageStatus.LOCKED
        assert "Programming Skills" in aiml_stage.unsatisfied_prereqs

def test_priority_ordering(app):
    """Test that recommended foundational skills are prioritized before locked skills."""
    user = {
        'Programming Skills': 1,
        'AI ML': 2
    }
    
    with app.app_context():
        roadmap = personalized_roadmap_service.generate_roadmap("AI ML Specialist", user)
        
        # Priority number is lower for more urgent items
        aiml_stage = next(s for s in roadmap.stages if s.skill == "AI ML")
        prog_stage = next(s for s in roadmap.stages if s.skill == "Programming Skills")
        
        assert prog_stage.priority < aiml_stage.priority
        
        # Verify array order matches priority logic
        assert roadmap.stages[0].skill == "Programming Skills" or roadmap.stages[0].priority <= prog_stage.priority

def test_api_integration(client):
    """Test the flask API integration accepts POST json."""
    payload = {
        "profile": {
            "Programming Skills": 7
        }
    }
    
    # Needs to match exactly a known valid role string from CAREERS
    response = client.post('/roadmap/AI ML Specialist', json=payload)
    assert response.status_code == 200
    
    data = response.get_json()
    assert data['career'] == "AI ML Specialist"
    assert "stages" in data
    assert "readiness_score" in data
