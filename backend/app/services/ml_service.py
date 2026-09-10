import logging
import joblib
import numpy as np
import pandas as pd
from flask import current_app

from backend.app.schemas.prediction import EXPECTED_SKILLS
from backend.app.utils.errors import InferenceError

logger = logging.getLogger(__name__)

class MLService:
    def __init__(self):
        self.pipeline = None
        self.label_encoder = None
        self._is_loaded = False

    def load_model(self):
        """Load the ML pipeline and label encoder artifacts from disk."""
        if self._is_loaded:
            return

        try:
            model_path = f"{current_app.config['MODEL_DIR']}/career_recommender_pipeline.joblib"
            le_path = f"{current_app.config['MODEL_DIR']}/label_encoder.pkl"
            
            logger.info(f"Loading ML pipeline from {model_path}")
            self.pipeline = joblib.load(model_path)
            
            logger.info(f"Loading label encoder from {le_path}")
            self.label_encoder = joblib.load(le_path)
            
            self._is_loaded = True
            logger.info("ML Service loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load ML artifacts: {str(e)}", exc_info=True)
            raise RuntimeError(f"ML Initialization Failed: {str(e)}")

    def get_raw_probabilities(self, validated_skill_data):
        """
        Takes validated dictionary of skills and returns a dictionary
        mapping every career name to its raw ML probability.
        """
        self.load_model()
        
        try:
            # Ensure order matches exactly the trained pipeline
            skill_values = [validated_skill_data.get(skill, 0) for skill in EXPECTED_SKILLS]
            
            # Construct DataFrame to fulfill pipeline feature name expectations
            input_df = pd.DataFrame([skill_values], columns=EXPECTED_SKILLS)
            
            # Execute pipeline
            probabilities = self.pipeline.predict_proba(input_df)[0]
            
            # Map probabilities to classes
            career_probs = {}
            for idx, prob in enumerate(probabilities):
                job = self.label_encoder.inverse_transform([idx])[0]
                career_probs[job] = prob
                
            return career_probs
        except Exception as e:
            logger.error(f"ML Pipeline Inference Failed: {str(e)}", exc_info=True)
            raise InferenceError(f"Failed to generate predictions: {str(e)}")

    def analyze_prediction(self, validated_skill_data):
        """
        Analyze skill values and provide qualitative feedback.
        """
        analysis = {
            'strengths': [],
            'improvements': [],
            'recommendations': []
        }

        for skill, value in validated_skill_data.items():
            if value >= 5:
                analysis['strengths'].append(f"{skill} (Level {value})")
            elif value <= 2 and value > 0:
                analysis['improvements'].append(f"{skill} (Level {value})")

        if analysis['improvements']:
            analysis['recommendations'].append("Focus on improving your weaker skills through online courses and practice")

        if len(analysis['strengths']) > 5:
            analysis['recommendations'].append("You have strong technical skills - consider leadership or specialized roles")

        return analysis

# Singleton instance for the service
ml_service = MLService()
