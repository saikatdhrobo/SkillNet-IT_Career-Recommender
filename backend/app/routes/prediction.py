from flask import Blueprint, render_template, request
import logging

from backend.app.schemas.prediction import validate_prediction_input, EXPECTED_SKILLS, get_skill_key
from backend.app.services.ml_service import ml_service
from backend.app.routes.main import SKILL_LEVELS

predict_bp = Blueprint('predict', __name__)
logger = logging.getLogger(__name__)

@predict_bp.route('/preview', methods=['POST'])
def preview():
    # Keep behavior identical for UI preview
    skill_data = {}
    for skill in EXPECTED_SKILLS:
        skill_key = get_skill_key(skill)
        # Defaults to 0 if not provided for preview logic
        skill_data[skill] = int(request.form.get(skill_key, 0))
    return render_template('preview.html', skill_data=skill_data, skill_levels=SKILL_LEVELS)

@predict_bp.route('/predict', methods=['POST'])
def predict():
    logger.info("Prediction requested")
    
    # 1. Validation Layer
    # Will raise ValidationError (HTTP 400) if invalid
    validated_skills = validate_prediction_input(request.form)
    
    # 2. Recommendation Engine Layer
    # Generates deterministically ranked list (Top 5 internally, we return Top 3 for UI compatibility if needed, but Top 5 is fine)
    # The template 'result.html' expects a list of dictionaries with 'rank', 'career', and 'match_percentage'.
    # The new engine provides these plus 'confidence_level', 'readiness_score', 'reasons', etc.
    from backend.app.services.recommendation_engine import recommendation_engine
    
    predictions = recommendation_engine.recommend_careers(validated_skills, top_n=5)
    
    # We still use ML service for the simple generic analysis block (strengths/weaknesses summary)
    # Alternatively we could use the new engine's reasons. 
    analysis = ml_service.analyze_prediction(validated_skills)
    
    # The UI requires skill_data dict
    return render_template('result.html', predictions=predictions, analysis=analysis, skill_data=validated_skills)
