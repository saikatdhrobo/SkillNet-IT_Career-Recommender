import pytest
import json

def get_valid_payload():
    return {
        'database_fundamentals': '5',
        'computer_architecture': '3',
        'distributed_computing_systems': '4',
        'cyber_security': '2',
        'networking': '3',
        'software_development': '6',
        'programming_skills': '7',
        'project_management': '4',
        'computer_forensics_fundamentals': '1',
        'technical_communication': '5',
        'ai_ml': '4',
        'software_engineering': '5',
        'business_analysis': '3',
        'communication_skills': '6',
        'data_science': '5',
        'troubleshooting_skills': '4',
        'graphics_designing': '2'
    }

def test_prediction_success(client):
    """Test successful ML prediction with valid skills."""
    payload = get_valid_payload()
    
    # Since it's a form submission, we send as form data
    response = client.post('/predict', data=payload)
    
    # Expected behavior: rendering result.html successfully
    assert response.status_code == 200
    assert b'Your Career Intelligence Dashboard' in response.data

def test_prediction_missing_field(client):
    """Test validation fails when a skill is missing."""
    payload = get_valid_payload()
    del payload['database_fundamentals']
    
    response = client.post('/predict', data=payload)
    
    # Expected behavior: 400 Bad Request JSON
    assert response.status_code == 400
    data = json.loads(response.data)
    assert data['error']['code'] == 'VALIDATION_ERROR'
    assert 'Missing required skill field' in data['error']['message']

def test_prediction_out_of_bounds(client):
    """Test validation fails for skills > 7 or < 0."""
    payload = get_valid_payload()
    payload['programming_skills'] = '8' # invalid
    
    response = client.post('/predict', data=payload)
    assert response.status_code == 400
    data = json.loads(response.data)
    assert data['error']['code'] == 'VALIDATION_ERROR'
    assert 'must be between 0 and 7' in data['error']['message']

def test_prediction_invalid_type(client):
    """Test validation fails for non-integer inputs."""
    payload = get_valid_payload()
    payload['programming_skills'] = 'excellent' # invalid type
    
    response = client.post('/predict', data=payload)
    assert response.status_code == 400
    data = json.loads(response.data)
    assert data['error']['code'] == 'VALIDATION_ERROR'
    assert 'Invalid type' in data['error']['message']
