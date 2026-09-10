from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum

class RoadmapStageStatus(str, Enum):
    COMPLETED = "completed"
    RECOMMENDED = "recommended"
    LOCKED = "locked"

@dataclass
class RoadmapStage:
    skill: str
    status: RoadmapStageStatus
    priority: int  # Lower number = higher priority
    target_level: int
    current_level: int
    gap: int
    reasons: List[str]
    tasks: List[str] = field(default_factory=list)
    prerequisites_met: bool = True
    unsatisfied_prereqs: List[str] = field(default_factory=list)

@dataclass
class PersonalizedRoadmap:
    career: str
    readiness_score: int
    stages: List[RoadmapStage]
    learning_resources: List[Dict[str, str]]
    certifications: List[str]
    projects: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "career": self.career,
            "readiness_score": self.readiness_score,
            "stages": [
                {
                    "skill": s.skill,
                    "status": s.status.value,
                    "priority": s.priority,
                    "target_level": s.target_level,
                    "current_level": s.current_level,
                    "gap": s.gap,
                    "reasons": s.reasons,
                    "tasks": s.tasks,
                    "prerequisites_met": s.prerequisites_met,
                    "unsatisfied_prereqs": s.unsatisfied_prereqs
                } for s in self.stages
            ],
            "learning_resources": self.learning_resources,
            "certifications": self.certifications,
            "projects": self.projects
        }
