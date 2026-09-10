from dataclasses import dataclass, field
from typing import Dict, List

@dataclass
class CareerMetadata:
    role: str
    primary_skills: Dict[str, int]
    secondary_skills: Dict[str, int]
    domain: str

# Canonical source of truth for Career Requirements mapping to the 17 ML features.
# Target values denote the expected proficiency level (0-7).
CAREERS = {
    "AI ML Specialist": CareerMetadata(
        role="AI ML Specialist",
        domain="AI ML",
        primary_skills={"AI ML": 6, "Data Science": 5, "Programming Skills": 5},
        secondary_skills={"Software Engineering": 4, "Database Fundamentals": 3}
    ),
    "API Specialist": CareerMetadata(
        role="API Specialist",
        domain="Backend Development",
        primary_skills={"Programming Skills": 6, "Software Development": 5, "Networking": 4},
        secondary_skills={"Database Fundamentals": 4, "Software Engineering": 4}
    ),
    "Application Support Engineer": CareerMetadata(
        role="Application Support Engineer",
        domain="Support",
        primary_skills={"Troubleshooting Skills": 6, "Database Fundamentals": 4, "Communication Skills": 5},
        secondary_skills={"Networking": 4, "Software Engineering": 3}
    ),
    "Business Analyst": CareerMetadata(
        role="Business Analyst",
        domain="Business",
        primary_skills={"Business Analysis": 6, "Communication Skills": 6, "Project Management": 5},
        secondary_skills={"Database Fundamentals": 3, "Technical Communication": 4}
    ),
    "Customer Service Executive": CareerMetadata(
        role="Customer Service Executive",
        domain="Support",
        primary_skills={"Communication Skills": 6, "Troubleshooting Skills": 4},
        secondary_skills={"Technical Communication": 4, "Business Analysis": 3}
    ),
    "Cyber Security Specialist": CareerMetadata(
        role="Cyber Security Specialist",
        domain="Security",
        primary_skills={"Cyber Security": 6, "Networking": 5, "Computer Forensics Fundamentals": 4},
        secondary_skills={"Programming Skills": 4, "Distributed Computing Systems": 3}
    ),
    "Data Scientist": CareerMetadata(
        role="Data Scientist",
        domain="Data Science",
        primary_skills={"Data Science": 6, "AI ML": 5, "Database Fundamentals": 5},
        secondary_skills={"Programming Skills": 5, "Business Analysis": 4}
    ),
    "Database Administrator": CareerMetadata(
        role="Database Administrator",
        domain="Data Management",
        primary_skills={"Database Fundamentals": 6, "Distributed Computing Systems": 4},
        secondary_skills={"Troubleshooting Skills": 4, "Networking": 3}
    ),
    "Graphics Designer": CareerMetadata(
        role="Graphics Designer",
        domain="Design",
        primary_skills={"Graphics Designing": 6, "Communication Skills": 4},
        secondary_skills={"Technical Communication": 3, "Project Management": 2}
    ),
    "Hardware Engineer": CareerMetadata(
        role="Hardware Engineer",
        domain="Hardware",
        primary_skills={"Computer Architecture": 6, "Troubleshooting Skills": 5},
        secondary_skills={"Networking": 3, "Distributed Computing Systems": 3}
    ),
    "Helpdesk Engineer": CareerMetadata(
        role="Helpdesk Engineer",
        domain="Support",
        primary_skills={"Troubleshooting Skills": 6, "Communication Skills": 5, "Networking": 4},
        secondary_skills={"Database Fundamentals": 3, "Computer Architecture": 3}
    ),
    "Information Security Specialist": CareerMetadata(
        role="Information Security Specialist",
        domain="Security",
        primary_skills={"Cyber Security": 6, "Computer Forensics Fundamentals": 5},
        secondary_skills={"Networking": 5, "Programming Skills": 3}
    ),
    "Networking Engineer": CareerMetadata(
        role="Networking Engineer",
        domain="Networking",
        primary_skills={"Networking": 6, "Distributed Computing Systems": 4, "Troubleshooting Skills": 5},
        secondary_skills={"Cyber Security": 4, "Computer Architecture": 3}
    ),
    "Project Manager": CareerMetadata(
        role="Project Manager",
        domain="Management",
        primary_skills={"Project Management": 6, "Communication Skills": 6, "Business Analysis": 4},
        secondary_skills={"Technical Communication": 5, "Software Engineering": 3}
    ),
    "Software Developer": CareerMetadata(
        role="Software Developer",
        domain="Development",
        primary_skills={"Software Development": 6, "Programming Skills": 6, "Software Engineering": 5},
        secondary_skills={"Database Fundamentals": 4, "Distributed Computing Systems": 3}
    ),
    "Software Tester": CareerMetadata(
        role="Software Tester",
        domain="Testing",
        primary_skills={"Software Engineering": 5, "Troubleshooting Skills": 5, "Programming Skills": 4},
        secondary_skills={"Database Fundamentals": 3, "Software Development": 4}
    ),
    "Technical Writer": CareerMetadata(
        role="Technical Writer",
        domain="Documentation",
        primary_skills={"Technical Communication": 6, "Communication Skills": 6},
        secondary_skills={"Software Development": 3, "Project Management": 3}
    )
}

def get_career_metadata(role: str) -> CareerMetadata:
    return CAREERS.get(role)
