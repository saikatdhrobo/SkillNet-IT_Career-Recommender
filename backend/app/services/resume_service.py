import sys
import os

# To import resume_builder which is in the root directory.
# A proper refactor would move it into backend, but the prompt says 
# "Do NOT implement resume security fixes yet unless required to keep the backend working."
# We'll just wrap the existing resume_builder to keep the app structure clean.

sys.path.append(os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))))

from resume_builder import ResumeGenerator

class ResumeService:
    def __init__(self):
        self.generator = ResumeGenerator()

    def generate_resume_pdf(self, user_data: dict):
        """
        Wraps the resume generator. Fixes the method mismatch crash 
        from Phase 1 where generate_pdf was called instead of generate_buffer.
        """
        return self.generator.generate_buffer(user_data)

resume_service = ResumeService()
