import os
import json
import logging
from flask import current_app

logger = logging.getLogger(__name__)

class RoadmapService:
    def __init__(self):
        self._cached_roadmaps = None

    def get_domain_for_role(self, role_name):
        domain_mapping = {
            'AI ML Specialist': 'AI ML',
            'API Specialist': 'Backend Development',
            'Application Support Engineer': 'Support',
            'Business Analyst': 'Business',
            'Customer Service Executive': 'Support',
            'Cyber Security Specialist': 'Security',
            'Data Scientist': 'Data Science',
            'Database Administrator': 'Data Management',
            'Graphics Designer': 'Design',
            'Hardware Engineer': 'Hardware',
            'Helpdesk Engineer': 'Support',
            'Information Security Specialist': 'Security',
            'Networking Engineer': 'Networking',
            'Project Manager': 'Management',
            'Software Developer': 'Development',
            'Software Tester': 'Testing',
            'Technical Writer': 'Documentation'
        }
        return domain_mapping.get(role_name, 'Technology')

    def get_default_roadmaps(self):
        """Fallback roadmaps if JSON files are missing."""
        return [
            {'name': 'AI ML Specialist', 'slug': 'ai_ml_specialist', 'domain': 'AI ML'},
            {'name': 'API Specialist', 'slug': 'api_specialist', 'domain': 'Backend Development'},
            {'name': 'Application Support Engineer', 'slug': 'application_support_engineer', 'domain': 'Support'},
            {'name': 'Business Analyst', 'slug': 'business_analyst', 'domain': 'Business'},
            {'name': 'Customer Service Executive', 'slug': 'customer_service_executive', 'domain': 'Support'},
            {'name': 'Cyber Security Specialist', 'slug': 'cyber_security_specialist', 'domain': 'Security'},
            {'name': 'Data Scientist', 'slug': 'data_scientist', 'domain': 'Data Science'},
            {'name': 'Database Administrator', 'slug': 'database_administrator', 'domain': 'Data Management'},
            {'name': 'Graphics Designer', 'slug': 'graphics_designer', 'domain': 'Design'},
            {'name': 'Hardware Engineer', 'slug': 'hardware_engineer', 'domain': 'Hardware'},
            {'name': 'Helpdesk Engineer', 'slug': 'helpdesk_engineer', 'domain': 'Support'},
            {'name': 'Information Security Specialist', 'slug': 'information_security_specialist', 'domain': 'Security'},
            {'name': 'Networking Engineer', 'slug': 'networking_engineer', 'domain': 'Networking'},
            {'name': 'Project Manager', 'slug': 'project_manager', 'domain': 'Management'},
            {'name': 'Software Developer', 'slug': 'software_developer', 'domain': 'Development'},
            {'name': 'Software Tester', 'slug': 'software_tester', 'domain': 'Testing'},
            {'name': 'Technical Writer', 'slug': 'technical_writer', 'domain': 'Documentation'}
        ]

    def get_default_roadmap(self, role):
        """Fallback single roadmap."""
        return {
            'role': role.replace('_', ' ').title(),
            'description': 'Roadmap details are currently being updated.',
            'steps': [
                {'title': 'Fundamentals', 'description': 'Learn the basics of this role.'},
                {'title': 'Advanced Skills', 'description': 'Master industry tools and practices.'},
                {'title': 'Portfolio', 'description': 'Build practical projects.'}
            ]
        }

    def get_all_roadmaps(self):
        """Fetch all roadmaps, caching them in memory for performance."""
        if self._cached_roadmaps is not None:
            return self._cached_roadmaps

        roadmaps = []
        roadmap_dir = current_app.config['ROADMAPS_DIR']
        
        try:
            if os.path.exists(roadmap_dir):
                for filename in os.listdir(roadmap_dir):
                    if filename.endswith('.json'):
                        role_name = filename.replace('.json', '').replace('_', ' ').title()
                        with open(os.path.join(roadmap_dir, filename), 'r') as f:
                            roadmap_data = json.load(f)
                        roadmaps.append({
                            'name': role_name,
                            'slug': filename.replace('.json', ''),
                            'domain': roadmap_data.get('domain', self.get_domain_for_role(role_name))
                        })
                self._cached_roadmaps = roadmaps
            else:
                logger.warning(f"Roadmap directory not found: {roadmap_dir}")
                self._cached_roadmaps = self.get_default_roadmaps()
        except Exception as e:
            logger.error(f"Error loading roadmaps: {e}", exc_info=True)
            self._cached_roadmaps = self.get_default_roadmaps()

        return self._cached_roadmaps

    def get_roadmap(self, role_slug):
        """Get a specific roadmap by slug."""
        roadmap_dir = current_app.config['ROADMAPS_DIR']
        roadmap_file = os.path.join(roadmap_dir, f"{role_slug.lower().replace(' ', '_')}.json")
        
        try:
            if os.path.exists(roadmap_file):
                with open(roadmap_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Failed to read roadmap {roadmap_file}: {e}", exc_info=True)
            
        return self.get_default_roadmap(role_slug)

roadmap_service = RoadmapService()
