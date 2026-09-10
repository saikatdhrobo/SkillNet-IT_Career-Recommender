from typing import Dict, List, Set

# Deterministic DAG of skill dependencies.
# Key: Skill Name, Value: List of prerequisite skill names.
# Assumptions are inferred based on logical progression (e.g., Programming must precede Data Science/Software Eng).
SKILL_PREREQUISITES: Dict[str, List[str]] = {
    "Programming Skills": [],
    "Database Fundamentals": [],
    "Computer Architecture": [],
    "Communication Skills": [],
    "Troubleshooting Skills": [],
    "Graphics Designing": [],
    "Technical Communication": ["Communication Skills"],
    "Project Management": ["Communication Skills"],
    "Business Analysis": ["Communication Skills", "Database Fundamentals"],
    "Networking": ["Computer Architecture"],
    "Cyber Security": ["Networking"],
    "Computer Forensics Fundamentals": ["Cyber Security"],
    "Software Development": ["Programming Skills"],
    "Software Engineering": ["Software Development"],
    "Distributed Computing Systems": ["Networking", "Database Fundamentals"],
    "Data Science": ["Programming Skills", "Database Fundamentals"],
    "AI ML": ["Data Science", "Programming Skills"]
}

def get_all_prerequisites(skill: str, visited: Set[str] = None) -> Set[str]:
    """Recursively fetch all prerequisites for a given skill to ensure deep resolution."""
    if visited is None:
        visited = set()
        
    if skill in visited:
        # Prevent infinite loops in case of malformed dictionary
        return set()
        
    visited.add(skill)
    
    prereqs = set(SKILL_PREREQUISITES.get(skill, []))
    deep_prereqs = set()
    
    for prereq in prereqs:
        deep_prereqs.update(get_all_prerequisites(prereq, visited))
        
    visited.remove(skill)
    return prereqs.union(deep_prereqs)

def calculate_topological_depths() -> Dict[str, int]:
    """Calculate the depth of each skill in the graph for sorting purposes."""
    depths = {}
    
    # Simple recursive resolution
    def get_depth(s: str, path: Set[str] = None) -> int:
        if path is None:
            path = set()
        if s in path:
            return 0 # Cycle detected, fallback
        if s in depths:
            return depths[s]
            
        prereqs = SKILL_PREREQUISITES.get(s, [])
        if not prereqs:
            depths[s] = 0
            return 0
            
        path.add(s)
        max_prereq_depth = max([get_depth(p, path) for p in prereqs])
        path.remove(s)
        
        depths[s] = max_prereq_depth + 1
        return depths[s]
        
    for skill in SKILL_PREREQUISITES.keys():
        get_depth(skill)
        
    return depths

# Pre-calculate depths on module load
SKILL_DEPTHS = calculate_topological_depths()
