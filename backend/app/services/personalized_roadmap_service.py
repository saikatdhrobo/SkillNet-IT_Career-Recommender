import os
import json
from typing import Dict, List, Any
from flask import current_app

from backend.app.schemas.roadmap import PersonalizedRoadmap, RoadmapStage, RoadmapStageStatus
from backend.app.services.career_metadata import get_career_metadata, CareerMetadata
from backend.app.services.skill_graph import SKILL_PREREQUISITES, SKILL_DEPTHS, get_all_prerequisites
from backend.app.services.recommendation_engine import recommendation_engine

# Mapping keywords to core skills for heuristic extraction
KEYWORD_TO_SKILL = {
    "programming": "Programming Skills",
    "python": "Programming Skills",
    "java ": "Programming Skills",
    "c++": "Programming Skills",
    "oop": "Software Development",
    "version control": "Software Development",
    "git": "Software Development",
    "web development": "Software Development",
    "backend": "Software Development",
    "data structure": "Software Engineering",
    "algorithm": "Software Engineering",
    "testing": "Software Engineering",
    "database": "Database Fundamentals",
    "sql": "Database Fundamentals",
    "nosql": "Database Fundamentals",
    "networking": "Networking",
    "tcp/ip": "Networking",
    "security": "Cyber Security",
    "cyber": "Cyber Security",
    "machine learning": "AI ML",
    "deep learning": "AI ML",
    "nlp": "AI ML",
    "data science": "Data Science",
    "pandas": "Data Science",
    "statistics": "Data Science",
    "cloud": "Distributed Computing Systems",
    "distributed": "Distributed Computing Systems",
    "docker": "Distributed Computing Systems",
    "communication": "Communication Skills",
    "writing": "Technical Communication",
    "business": "Business Analysis",
    "project": "Project Management",
    "agile": "Project Management",
    "hardware": "Computer Architecture",
    "architecture": "Computer Architecture",
    "troubleshoot": "Troubleshooting Skills",
    "graphics": "Graphics Designing",
    "ui/ux": "Graphics Designing",
    "forensics": "Computer Forensics Fundamentals"
}

class PersonalizedRoadmapService:
    def _load_static_roadmap(self, role: str) -> Dict[str, Any]:
        """Loads the raw static JSON roadmap."""
        filename = role.lower().replace(" ", "_").replace("/", "_") + ".json"
        filepath = os.path.join(current_app.config['ROADMAPS_DIR'], filename)
        
        if not os.path.exists(filepath):
            return {}
            
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _determine_stage_status(self, skill: str, current: int, target: int, user_profile: Dict[str, int]) -> tuple[RoadmapStageStatus, List[str]]:
        """Determines if a skill is completed, recommended, or locked by prereqs."""
        if current >= target:
            return RoadmapStageStatus.COMPLETED, []
            
        prereqs = SKILL_PREREQUISITES.get(skill, [])
        unsatisfied = []
        for p in prereqs:
            # We assume a prerequisite needs at least level 4 to be considered 'satisfied' as a foundation
            # Or we can check if they meet the target for that prereq (if it's a required skill)
            p_current = user_profile.get(p, 0)
            if p_current < 4: 
                unsatisfied.append(p)
                
        if unsatisfied:
            return RoadmapStageStatus.LOCKED, unsatisfied
            
        return RoadmapStageStatus.RECOMMENDED, []

    def _map_static_tasks_to_skills(self, static_data: Dict[str, Any], target_skills: set) -> Dict[str, List[str]]:
        """Uses heuristics to map weekly plan items to the core skills."""
        mapped_tasks = {skill: [] for skill in target_skills}
        mapped_tasks["Role-Specific Training"] = []
        
        weekly_plan = static_data.get("weekly_plan", [])
        
        for week in weekly_plan:
            focus = week.get("focus", "").lower()
            tasks_list = week.get("tasks", [])
            combined_text = focus + " " + " ".join(tasks_list).lower()
            
            assigned_skill = None
            for keyword, skill in KEYWORD_TO_SKILL.items():
                if keyword in combined_text and skill in target_skills:
                    assigned_skill = skill
                    break
                    
            task_string = f"Week {week.get('week')}: {week.get('focus')} - " + ", ".join(tasks_list)
            
            if assigned_skill:
                mapped_tasks[assigned_skill].append(task_string)
            else:
                mapped_tasks["Role-Specific Training"].append(task_string)
                
        return mapped_tasks

    def generate_roadmap(self, role: str, user_profile: Dict[str, int] = None) -> PersonalizedRoadmap:
        if user_profile is None:
            user_profile = {} # Empty profile implies complete beginner
            
        metadata = get_career_metadata(role)
        if not metadata:
            raise ValueError(f"Unknown career role: {role}")
            
        static_data = self._load_static_roadmap(role)
        
        # 1. Gather all required skills
        all_reqs = {**metadata.primary_skills, **metadata.secondary_skills}
        target_skills = set(all_reqs.keys())
        
        # 2. Map static tasks
        mapped_tasks = self._map_static_tasks_to_skills(static_data, target_skills)
        
        stages = []
        
        # 3. Create stages for each required skill
        for skill, target in all_reqs.items():
            current = user_profile.get(skill, 0)
            gap = target - current
            
            status, unsatisfied = self._determine_stage_status(skill, current, target, user_profile)
            
            # Priority Logic:
            # Completed = lowest priority (1000)
            # Locked = Medium priority (depends on depth) -> 500 + depth
            # Recommended = Highest priority -> 100 - gap
            depth = SKILL_DEPTHS.get(skill, 0)
            if status == RoadmapStageStatus.COMPLETED:
                priority = 1000 + depth
            elif status == RoadmapStageStatus.LOCKED:
                priority = 500 + depth
            else:
                # Higher gap = lower numerical priority value (meaning it comes first)
                priority = 100 - gap + (depth * 10) 
                
            reasons = []
            if status == RoadmapStageStatus.COMPLETED:
                reasons.append(f"You already meet or exceed the target level of {target}.")
            elif status == RoadmapStageStatus.LOCKED:
                reasons.append(f"This skill is locked. You must first improve your foundational skills: {', '.join(unsatisfied)}.")
            else:
                reasons.append(f"You have a skill gap of {gap} levels (Current: {current}, Target: {target}).")
                
            stage = RoadmapStage(
                skill=skill,
                status=status,
                priority=priority,
                target_level=target,
                current_level=current,
                gap=gap,
                reasons=reasons,
                tasks=mapped_tasks.get(skill, []),
                prerequisites_met=(status != RoadmapStageStatus.LOCKED),
                unsatisfied_prereqs=unsatisfied
            )
            stages.append(stage)
            
        # 4. Add "Role-Specific Training" catch-all stage if tasks exist
        role_tasks = mapped_tasks.get("Role-Specific Training", [])
        if role_tasks:
            stages.append(RoadmapStage(
                skill="Role-Specific Training",
                status=RoadmapStageStatus.RECOMMENDED,
                priority=200, # Put it after required skill gaps
                target_level=0,
                current_level=0,
                gap=0,
                reasons=["Domain specific practical training and final projects."],
                tasks=role_tasks,
                prerequisites_met=True,
                unsatisfied_prereqs=[]
            ))
            
        # 5. Sort stages by Priority
        stages.sort(key=lambda x: x.priority)
        
        # 6. Readiness Score (from Phase 3)
        readiness_score = recommendation_engine._calculate_readiness(user_profile, metadata)
        
        return PersonalizedRoadmap(
            career=role,
            readiness_score=readiness_score,
            stages=stages,
            learning_resources=static_data.get("learning_resources", []),
            certifications=static_data.get("certifications", []),
            projects=static_data.get("projects", [])
        )

personalized_roadmap_service = PersonalizedRoadmapService()
