from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

@dataclass
class ParsedResume:
    name: str
    email: str
    phone: str
    summary: str
    experience: str
    education: str
    skills: str
    projects: str

@dataclass
class ExtractedSkill:
    skill_name: str
    evidence: str
    confidence: str

@dataclass
class ResumeAnalysisResult:
    ats_score: int
    missing_skills: List[str]
    weak_evidence: List[str]
    recommendations: List[str]
    extracted_skills: List[ExtractedSkill]
    matched_careers: List[Dict[str, Any]]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "ats_score": self.ats_score,
            "missing_skills": self.missing_skills,
            "weak_evidence": self.weak_evidence,
            "recommendations": self.recommendations,
            "extracted_skills": [
                {
                    "skill_name": s.skill_name,
                    "evidence": s.evidence,
                    "confidence": s.confidence
                } for s in self.extracted_skills
            ],
            "matched_careers": self.matched_careers
        }
