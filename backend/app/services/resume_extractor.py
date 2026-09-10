import re
from typing import List, Dict, Any
from backend.app.schemas.resume import ParsedResume, ExtractedSkill
from backend.app.schemas.prediction import EXPECTED_SKILLS

# Keywords mapping to the 17 core SkillNet skills
RESUME_SKILL_KEYWORDS = {
    "Programming Skills": ["python", "java", "c++", "c#", "ruby", "php", "go", "rust", "programming", "coding"],
    "Software Development": ["software development", "web development", "backend", "frontend", "full stack", "react", "node", "django", "spring"],
    "Software Engineering": ["software engineering", "software engineer", "algorithms", "data structures", "system design", "testing", "ci/cd", "agile", "scrum"],
    "Database Fundamentals": ["sql", "mysql", "postgresql", "mongodb", "database", "rdbms", "nosql", "redis", "oracle"],
    "Networking": ["networking", "tcp/ip", "dns", "http", "routing", "switching", "firewall", "cisco", "lan", "wan"],
    "Cyber Security": ["security", "cyber", "penetration testing", "vulnerability", "encryption", "owasp", "infosec", "soc"],
    "Computer Forensics Fundamentals": ["forensics", "incident response", "malware analysis", "wireshark", "memory analysis"],
    "AI ML": ["machine learning", "deep learning", "ai", "artificial intelligence", "nlp", "tensorflow", "pytorch", "keras"],
    "Data Science": ["data science", "pandas", "numpy", "statistics", "data analysis", "data visualization", "matplotlib", "seaborn"],
    "Distributed Computing Systems": ["distributed systems", "cloud", "aws", "azure", "gcp", "docker", "kubernetes", "microservices", "hadoop", "spark"],
    "Computer Architecture": ["computer architecture", "hardware", "assembly", "os", "operating systems", "linux", "unix"],
    "Troubleshooting Skills": ["troubleshoot", "debugging", "support", "helpdesk", "issue resolution", "technical support"],
    "Communication Skills": ["communication", "presentation", "public speaking", "negotiation", "collaboration", "leadership"],
    "Technical Communication": ["technical writing", "documentation", "api docs", "whitepapers", "user manuals", "confluence"],
    "Business Analysis": ["business analysis", "requirements gathering", "stakeholder", "process improvement", "bpm", "use cases"],
    "Project Management": ["project management", "pmp", "agile", "scrum master", "jira", "kanban", "budgeting", "sprint"],
    "Graphics Designing": ["graphics", "ui/ux", "design", "photoshop", "illustrator", "figma", "adobe", "wireframing"]
}

class ResumeExtractorService:
    
    def _find_evidence(self, keyword: str, text_blocks: Dict[str, str]) -> str:
        """Finds the sentence containing the keyword for evidence."""
        pattern = re.compile(r'([^.]*?(?:\b' + re.escape(keyword) + r'\b)[^.]*\.)', re.IGNORECASE)
        for section, text in text_blocks.items():
            if not text:
                continue
            match = pattern.search(text)
            if match:
                return f"Found '{keyword}' in {section}: \"{match.group(1).strip()}\""
        return f"Found mention of '{keyword}'"

    def extract_skills(self, resume: ParsedResume) -> List[ExtractedSkill]:
        extracted = []
        
        text_blocks = {
            "Summary": resume.summary,
            "Experience": resume.experience,
            "Education": resume.education,
            "Skills": resume.skills,
            "Projects": resume.projects
        }
        
        # Lowercase everything for matching
        combined_text = " ".join([t for t in text_blocks.values() if t]).lower()
        
        found_skills = set()
        
        for skill_category, keywords in RESUME_SKILL_KEYWORDS.items():
            for keyword in keywords:
                if re.search(r'\b' + re.escape(keyword) + r'\b', combined_text):
                    if skill_category not in found_skills:
                        evidence = self._find_evidence(keyword, text_blocks)
                        
                        # Confidence heuristic: if it's explicitly in "Skills" section, it's HIGH.
                        # If found in Experience/Projects, it's MEDIUM.
                        # If only in Summary, it's LOW.
                        confidence = "LOW"
                        if resume.skills and re.search(r'\b' + re.escape(keyword) + r'\b', resume.skills.lower()):
                            confidence = "HIGH"
                        elif (resume.experience and re.search(r'\b' + re.escape(keyword) + r'\b', resume.experience.lower())) or \
                             (resume.projects and re.search(r'\b' + re.escape(keyword) + r'\b', resume.projects.lower())):
                            confidence = "MEDIUM"
                            
                        extracted.append(ExtractedSkill(
                            skill_name=skill_category,
                            evidence=evidence,
                            confidence=confidence
                        ))
                        found_skills.add(skill_category)
                        break # Only need one piece of evidence per skill category

        return extracted
        
    def create_synthetic_profile(self, extracted_skills: List[ExtractedSkill]) -> Dict[str, int]:
        """
        Creates a synthetic 1-7 level profile based on extraction confidence.
        HIGH confidence -> Level 6
        MEDIUM confidence -> Level 4
        LOW confidence -> Level 2
        Not found -> Level 0
        """
        profile = {skill: 0 for skill in EXPECTED_SKILLS}
        
        for skill in extracted_skills:
            if skill.skill_name in profile:
                if skill.confidence == "HIGH":
                    profile[skill.skill_name] = 6
                elif skill.confidence == "MEDIUM":
                    profile[skill.skill_name] = 4
                else:
                    profile[skill.skill_name] = 2
                    
        return profile

resume_extractor = ResumeExtractorService()
