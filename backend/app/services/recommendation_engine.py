import logging
from typing import Dict, List, Any

from backend.app.services.ml_service import ml_service
from backend.app.services.career_metadata import CAREERS, get_career_metadata

logger = logging.getLogger(__name__)

class RecommendationEngine:
    """
    Intelligent Career Recommendation Engine.
    Combines ML model probabilities with deterministic career fit and skill gap analysis.
    """
    def __init__(self):
        pass

    def _determine_confidence(self, probability: float) -> str:
        """Assigns a discrete confidence label based on ML probability."""
        if probability >= 0.35:
            return "HIGH"
        elif probability >= 0.15:
            return "MEDIUM"
        return "LOW"

    def _calculate_skill_compatibility(self, user_profile: Dict[str, int], metadata) -> float:
        """
        Calculates how well the user's skills match the target requirements.
        Returns a score from 0.0 to 1.0.
        """
        total_weight = 0.0
        earned_score = 0.0

        # Evaluate primary skills (weight = 2)
        for skill, target_level in metadata.primary_skills.items():
            user_level = user_profile.get(skill, 0)
            weight = 2.0
            total_weight += weight
            
            if user_level >= target_level:
                earned_score += weight
            else:
                # Proportional penalty
                penalty = (target_level - user_level) / 7.0
                earned_score += weight * max(0.0, 1.0 - penalty)

        # Evaluate secondary skills (weight = 1)
        for skill, target_level in metadata.secondary_skills.items():
            user_level = user_profile.get(skill, 0)
            weight = 1.0
            total_weight += weight
            
            if user_level >= target_level:
                earned_score += weight
            else:
                penalty = (target_level - user_level) / 7.0
                earned_score += weight * max(0.0, 1.0 - penalty)

        if total_weight == 0:
            return 0.0
            
        return earned_score / total_weight

    def _calculate_interest_alignment(self, user_profile: Dict[str, int], metadata) -> float:
        """
        Calculates interest alignment (0.0 to 1.0).
        If user rates a primary skill as 0 (Not Interested), massive penalty.
        Otherwise, averages the ratings of primary skills.
        """
        primary_ratings = [user_profile.get(s, 0) for s in metadata.primary_skills.keys()]
        
        if not primary_ratings:
            return 0.0

        if 0 in primary_ratings:
            # Active disinterest in a core skill immediately torpedoes alignment
            return 0.1 

        # Average rating relative to max scale (7)
        avg_rating = sum(primary_ratings) / len(primary_ratings)
        return avg_rating / 7.0

    def _calculate_readiness(self, user_profile: Dict[str, int], metadata) -> int:
        """
        Absolute readiness score (0-100) based strictly on meeting target thresholds.
        """
        total_target = 0
        total_achieved = 0

        all_reqs = {**metadata.primary_skills, **metadata.secondary_skills}
        
        for skill, target in all_reqs.items():
            total_target += target
            user_level = user_profile.get(skill, 0)
            total_achieved += min(user_level, target)

        if total_target == 0:
            return 0
            
        return int(round((total_achieved / total_target) * 100))

    def _generate_explanations(self, user_profile: Dict[str, int], metadata) -> Dict[str, Any]:
        """Generates strengths, skill gaps, and human-readable reasons."""
        strengths = []
        skill_gaps = []
        reasons = []

        all_reqs = {**metadata.primary_skills, **metadata.secondary_skills}
        
        for skill, target in all_reqs.items():
            user_level = user_profile.get(skill, 0)
            if user_level >= target:
                strengths.append(skill)
                if skill in metadata.primary_skills and user_level >= 5:
                    reasons.append(f"Your high proficiency in {skill} (Level {user_level}) is a strong asset for this role.")
            else:
                gap = target - user_level
                skill_gaps.append({
                    "skill": skill,
                    "user_level": user_level,
                    "target_level": target,
                    "gap": gap
                })

        # Interest checks
        for skill in metadata.primary_skills:
            if user_profile.get(skill, 0) == 0:
                reasons.append(f"Warning: You indicated 'Not Interested' (Level 0) in {skill}, which is a core requirement.")

        if not reasons:
            if strengths:
                reasons.append("Your current skill set shows solid foundational alignment with this role.")
            else:
                reasons.append("Significant upskilling is required to meet the core demands of this role.")

        return {
            "strengths": strengths,
            "skill_gaps": sorted(skill_gaps, key=lambda x: x['gap'], reverse=True),
            "reasons": reasons
        }

    def recommend_careers(self, user_profile: Dict[str, int], top_n: int = 5) -> List[Dict[str, Any]]:
        """
        The main recommendation pipeline.
        Returns a deterministically ranked list of career recommendations.
        """
        logger.info("Generating intelligent career recommendations")
        
        # 1. Get raw ML probabilities
        raw_probs = ml_service.get_raw_probabilities(user_profile)
        
        scored_careers = []
        
        # 2. Evaluate all 17 careers
        for role_name, metadata in CAREERS.items():
            prob = raw_probs.get(role_name, 0.0)
            
            # Sub-scores
            compatibility = self._calculate_skill_compatibility(user_profile, metadata)
            interest = self._calculate_interest_alignment(user_profile, metadata)
            
            # Weighted Career Fit (0-100)
            career_fit_score = int(round((compatibility * 0.7 + interest * 0.3) * 100))
            readiness_score = self._calculate_readiness(user_profile, metadata)
            
            # Explanations
            explanations = self._generate_explanations(user_profile, metadata)
            
            scored_careers.append({
                "career": role_name,
                "career_fit_score": career_fit_score,
                # match_percentage is aliased to career_fit_score for backwards compatibility with UI
                "match_percentage": career_fit_score, 
                "model_confidence": round(prob, 4),
                "confidence_level": self._determine_confidence(prob),
                "readiness_score": readiness_score,
                "strengths": explanations["strengths"],
                "skill_gaps": explanations["skill_gaps"],
                "reasons": explanations["reasons"]
            })
            
        # 3. Rank primarily by deterministic career_fit_score. 
        # Break ties using ML model_confidence, then alphabetically.
        scored_careers.sort(key=lambda x: (x['career_fit_score'], x['model_confidence'], x['career']), reverse=True)
        
        # 4. Inject visual rank
        for rank, career_data in enumerate(scored_careers, start=1):
            career_data["rank"] = rank
            
        return scored_careers[:top_n]

recommendation_engine = RecommendationEngine()
