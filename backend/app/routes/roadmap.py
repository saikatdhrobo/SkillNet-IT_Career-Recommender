from flask import Blueprint, render_template, request, jsonify

from backend.app.services.roadmap_service import roadmap_service
from backend.app.services.personalized_roadmap_service import personalized_roadmap_service

roadmap_bp = Blueprint('roadmap', __name__)

@roadmap_bp.route('/roadmap_selector')
def roadmap_selector():
    roadmaps = roadmap_service.get_all_roadmaps()
    return render_template('roadmap_selector.html', roadmaps=roadmaps)

@roadmap_bp.route('/roadmap/<role>', methods=['GET', 'POST'])
def roadmap(role):
    from flask import abort
    # Support for Personalized API and Form Submission
    if request.method == 'POST':
        user_profile = {}
        if request.is_json:
            user_profile = request.json.get('profile', {})
        else:
            import json
            profile_json_str = request.form.get('profile_json')
            if profile_json_str:
                user_profile = json.loads(profile_json_str)
                
        try:
            personalized = personalized_roadmap_service.generate_roadmap(role, user_profile)
        except ValueError:
            abort(404)
        
        if request.is_json or request.headers.get('Accept') == 'application/json':
            return jsonify(personalized.to_dict())
        else:
            return render_template('personalized_roadmap.html', roadmap=personalized, role=role)
            
    # Legacy HTML fallback for direct GET links to prevent breaking existing frontend
    # Validate the career exists before rendering a default roadmap
    from backend.app.services.career_metadata import get_career_metadata
    if not get_career_metadata(role):
        abort(404)
        
    roadmap_data = roadmap_service.get_roadmap(role)
    return render_template('roadmap.html', roadmap=roadmap_data, role=role)
