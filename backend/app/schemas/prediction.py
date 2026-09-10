from backend.app.utils.errors import ValidationError

# The exact list of skills expected by the ML model
EXPECTED_SKILLS = [
    'Database Fundamentals', 'Computer Architecture', 'Distributed Computing Systems',
    'Cyber Security', 'Networking', 'Software Development', 'Programming Skills',
    'Project Management', 'Computer Forensics Fundamentals', 'Technical Communication',
    'AI ML', 'Software Engineering', 'Business Analysis', 'Communication Skills',
    'Data Science', 'Troubleshooting Skills', 'Graphics Designing'
]

def get_skill_key(skill_name):
    """Convert a display skill name to its form key equivalent."""
    return skill_name.lower().replace(' ', '_')

def validate_prediction_input(form_data):
    """
    Validates the input dictionary from the prediction form.
    Checks that all required keys exist and values are integers between 0 and 7.
    Returns a validated dictionary mapping the original skill name to its integer value.
    """
    validated_data = {}
    
    for skill in EXPECTED_SKILLS:
        skill_key = get_skill_key(skill)
        
        if skill_key not in form_data:
            raise ValidationError(f"Missing required skill field: {skill_key}")
            
        value_str = form_data.get(skill_key)
        
        try:
            value = int(value_str)
        except (ValueError, TypeError):
            raise ValidationError(f"Invalid type for {skill_key}. Must be an integer.")
            
        if not (0 <= value <= 7):
            raise ValidationError(f"Value for {skill_key} must be between 0 and 7. Got {value}.")
            
        validated_data[skill] = value
        
    return validated_data
