from typing import List, Dict, Any, Optional
from backend.app.schemas.resume import ParsedResume, ResumeAnalysisResult, ExtractedSkill
from backend.app.services.resume_extractor import resume_extractor
from backend.app.services.recommendation_engine import recommendation_engine
from backend.app.services.personalized_roadmap_service import personalized_roadmap_service
from backend.app.services.career_metadata import get_career_metadata

class ResumeAnalyzerService:
    
    def _evaluate_section_completeness(self, resume: ParsedResume) -> tuple[int, List[str]]:
        """Evaluates whether critical sections exist and returns a score out of 30."""
        score = 0
        recommendations = []
        
        if resume.experience and len(resume.experience.split()) > 20:
            score += 15
        else:
            recommendations.append("Your 'Experience' section is missing or too brief. Add detailed bullet points starting with action verbs.")
            
        if resume.projects and len(resume.projects.split()) > 15:
            score += 10
        else:
            recommendations.append("Consider adding a 'Projects' section to demonstrate practical application of your skills.")
            
        if resume.summary and len(resume.summary.split()) > 10:
            score += 5
        else:
            recommendations.append("Add a professional summary (3-4 sentences) highlighting your career goals and top strengths.")
            
        return score, recommendations

    def _evaluate_evidence_quality(self, extracted_skills: List[ExtractedSkill]) -> tuple[int, List[str]]:
        """Evaluates the confidence of extracted skills. Max 30 points."""
        score = 0
        weak_evidence = []
        
        if not extracted_skills:
            return 0, ["No core IT skills were detected in your resume."]
            
        points_per_skill = 30.0 / min(len(extracted_skills), 10) # Cap at 10 skills for scoring
        
        for i, skill in enumerate(extracted_skills):
            if i >= 10:
                break
                
            if skill.confidence == "HIGH":
                score += points_per_skill
            elif skill.confidence == "MEDIUM":
                score += (points_per_skill * 0.7)
            else:
                score += (points_per_skill * 0.3)
                weak_evidence.append(f"'{skill.skill_name}' was found in your summary, but lacks concrete evidence in your Experience or Projects sections.")
                
        return int(round(score)), weak_evidence

    def _evaluate_target_career_coverage(self, synthetic_profile: Dict[str, int], target_career: str) -> tuple[int, List[str]]:
        """Evaluates how well the resume covers the target career's requirements. Max 40 points."""
        metadata = get_career_metadata(target_career)
        if not metadata:
            return 0, []
            
        missing_skills = []
        total_weight = 0.0
        earned = 0.0
        
        all_reqs = {**metadata.primary_skills, **metadata.secondary_skills}
        
        for skill, target in all_reqs.items():
            weight = 2.0 if skill in metadata.primary_skills else 1.0
            total_weight += weight
            
            user_level = synthetic_profile.get(skill, 0)
            if user_level == 0:
                missing_skills.append(skill)
            elif user_level >= target:
                earned += weight
            else:
                earned += weight * (user_level / target)
                
        if total_weight == 0:
            return 0, []
            
        score = int(round((earned / total_weight) * 40))
        return score, missing_skills

    def analyze_resume(self, resume: ParsedResume, target_career: str = None) -> ResumeAnalysisResult:
        """
        End-to-End intelligence pipeline for a resume.
        """
        # 1. Extract Skills
        extracted_skills = resume_extractor.extract_skills(resume)
        
        # 2. Build synthetic ML profile
        synthetic_profile = resume_extractor.create_synthetic_profile(extracted_skills)
        
        # 3. Get Career Recommendations
        # Top 3 matches based purely on the resume text!
        matched_careers = recommendation_engine.recommend_careers(synthetic_profile, top_n=3)
        
        # Determine the target for gap analysis (either user provided, or the #1 ML match)
        eval_career = target_career if target_career else matched_careers[0]['career']
        
        # 4. ATS Scoring components
        sec_score, section_recs = self._evaluate_section_completeness(resume)
        ev_score, weak_evidence = self._evaluate_evidence_quality(extracted_skills)
        cov_score, missing_skills = self._evaluate_target_career_coverage(synthetic_profile, eval_career)
        
        total_ats_score = min(100, sec_score + ev_score + cov_score)
        
        recommendations = section_recs
        if missing_skills:
            recommendations.append(f"Your resume is missing keywords for critical '{eval_career}' skills: {', '.join(missing_skills[:3])}. Add them if you possess these skills.")
            
        return ResumeAnalysisResult(
            ats_score=total_ats_score,
            missing_skills=missing_skills,
            weak_evidence=weak_evidence,
            recommendations=recommendations,
            extracted_skills=extracted_skills,
            matched_careers=matched_careers
        )

resume_analyzer = ResumeAnalyzerService()
