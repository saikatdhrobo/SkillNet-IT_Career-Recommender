# resume_builder.py
import logging
from io import BytesIO
from markupsafe import escape
from xhtml2pdf import pisa

logger = logging.getLogger(__name__)

class ResumeGenerator:
    def __init__(self):
        pass

    def generate_html(self, user_data: dict) -> str:
        """Generate safe, escaped resume HTML."""
        
        # Rigorously escape all user input to prevent XSS/HTML Injection
        safe_name = escape(user_data.get("name") or "Your Name")
        safe_email = escape(user_data.get("email") or "")
        safe_phone = escape(user_data.get("phone") or "")
        safe_address = escape(user_data.get("address") or "")
        safe_summary = escape(user_data.get("summary") or "")
        safe_experience = escape(user_data.get("experience") or "")
        safe_education = escape(user_data.get("education") or "")
        safe_skills = escape(user_data.get("skills") or "")
        safe_projects = escape(user_data.get("projects") or "")
        
        # Replace newlines with <br> after escaping so formatting is preserved safely
        safe_summary = str(safe_summary).replace('\n', '<br>')
        safe_experience = str(safe_experience).replace('\n', '<br>')
        safe_education = str(safe_education).replace('\n', '<br>')
        safe_skills = str(safe_skills).replace('\n', '<br>')
        safe_projects = str(safe_projects).replace('\n', '<br>')

        html = f"""
        <html>
        <head>
            <style>
                body {{
                    font-family: "Times New Roman", serif;
                    background: #fff;
                    margin: 20px;
                    padding: 0;
                    color: #222;
                }}
                .resume-container {{
                    max-width: 800px;
                    margin: auto;
                    padding: 20px;
                    border: 1px solid #ddd;
                    border-radius: 8px;
                    background: #fafafa;
                }}
                h1 {{
                    color: #334ebf;
                    margin-bottom: 0;
                }}
                h2 {{
                    color: #334ebf;
                    font-size: 1.2rem;
                    border-bottom: 1px solid #ddd;
                    padding-bottom: 4px;
                    margin-top: 18px;
                }}
                p {{
                    margin: 4px 0;
                    line-height: 1.4;
                }}
                .section {{
                    margin-bottom: 10px;
                }}
            </style>
        </head>
        <body>
            <div class="resume-container">
                <h1>{safe_name}</h1>
                <p><b>Email:</b> {safe_email}</p>
                <p><b>Phone:</b> {safe_phone}</p>
                <p><b>Address:</b> {safe_address}</p>

                <div class="section">
                    <h2>Summary</h2>
                    <p>{safe_summary}</p>
                </div>
                <div class="section">
                    <h2>Experience</h2>
                    <p>{safe_experience}</p>
                </div>
                <div class="section">
                    <h2>Education</h2>
                    <p>{safe_education}</p>
                </div>
                <div class="section">
                    <h2>Skills</h2>
                    <p>{safe_skills}</p>
                </div>
                <div class="section">
                    <h2>Projects</h2>
                    <p>{safe_projects}</p>
                </div>
            </div>
        </body>
        </html>
        """
        return html

    def generate_buffer(self, user_data: dict) -> BytesIO:
        """Return resume PDF as a BytesIO buffer using xhtml2pdf."""
        html_content = self.generate_html(user_data)
        
        pdf_buffer = BytesIO()
        pisa_status = pisa.CreatePDF(
            html_content, dest=pdf_buffer
        )
        
        if pisa_status.err:
            logger.error("xhtml2pdf encountered errors during PDF generation.")
            raise RuntimeError("Failed to generate PDF.")
            
        pdf_buffer.seek(0)
        return pdf_buffer

