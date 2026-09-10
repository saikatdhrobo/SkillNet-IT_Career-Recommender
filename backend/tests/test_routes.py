def test_index_page(client):
    """Test that the index page loads correctly."""
    response = client.get('/')
    assert response.status_code == 200
    assert b'SkillNet' in response.data

def test_skills_page(client):
    """Test that the skills assessment page loads."""
    response = client.get('/skills')
    assert response.status_code == 200

def test_roadmap_selector_page(client):
    """Test the roadmap explorer."""
    response = client.get('/roadmap_selector')
    assert response.status_code == 200

def test_about_page(client):
    """Test about page."""
    response = client.get('/about')
    assert response.status_code == 200

def test_404_page(client):
    """Test a non-existent route."""
    response = client.get('/does_not_exist')
    assert response.status_code == 404
