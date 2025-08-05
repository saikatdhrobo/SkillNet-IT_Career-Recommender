import io
from xhtml2pdf import pisa
from flask import render_template_string

class ResumeGenerator:
    def __init__(self):
        self.template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body { font-family: Arial, sans-serif; margin: 0; padding: 20px; }
                .header { text-align: center; border-bottom: 2px solid #333; padding-bottom: 10px; }
                .header h1 { margin: 0; color: #333; }
                .contact-info { text-align: center; margin: 10px 0; }
                .section { margin: 20px 0; }
                .section h2 { color: #333; border-bottom: 1px solid #ccc; padding-bottom: 5px; }
                .section p, .section ul { margin: 10px 0; }
                ul { padding-left: 20px; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>{{ name }}</h1>
                <div class="contact-info">
                    <p>{{ email }} | {{ phone }} | {{ address }}</p>
                </div>
            </div>
            
            {% if summary %}
            <div class="section">
                <h2>Professional Summary</h2>
                <p>{{ summary }}</p>
            </div>
            {% endif %}
            
            {% if experience %}
            <div class="section">
                <h2>Experience</h2>
                <p>{{ experience | replace('\n', '<br>') | safe }}</p>
            </div>
            {% endif %}
            
            {% if education %}
            <div class="section">
                <h2>Education</h2>
                <p>{{ education | replace('\n', '<br>') | safe }}</p>
            </div>
            {% endif %}
            
            {% if skills %}
            <div class="section">
                <h2>Skills</h2>
                <p>{{ skills | replace('\n', '<br>') | safe }}</p>
            </div>
            {% endif %}
            
            {% if projects %}
            <div class="section">
                <h2>Projects</h2>
                <p>{{ projects | replace('\n', '<br>') | safe }}</p>
            </div>
            {% endif %}
        </body>
        </html>
        """
    
    def generate_pdf(self, user_data):
        """Generate PDF resume from user data"""
        try:
            # Render HTML template
            html_content = render_template_string(self.template, **user_data)
            
            # Create PDF
            pdf_buffer = io.BytesIO()
            pisa_status = pisa.CreatePDF(html_content, dest=pdf_buffer)
            
            if pisa_status.err:
                raise Exception("PDF generation failed")
            
            pdf_buffer.seek(0)
            return pdf_buffer
            
        except Exception as e:
            # Fallback: create a simple text-based PDF
            return self._create_fallback_pdf(user_data)
    
    def _create_fallback_pdf(self, user_data):
        """Create a simple fallback PDF if xhtml2pdf fails"""
        simple_html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; padding: 20px;">
            <h1>{user_data.get('name', 'Resume')}</h1>
            <p><strong>Email:</strong> {user_data.get('email', '')}</p>
            <p><strong>Phone:</strong> {user_data.get('phone', '')}</p>
            <p><strong>Address:</strong> {user_data.get('address', '')}</p>
            <h2>Summary</h2>
            <p>{user_data.get('summary', '')}</p>
            <h2>Experience</h2>
            <p>{user_data.get('experience', '').replace(chr(10), '<br>')}</p>
            <h2>Education</h2>
            <p>{user_data.get('education', '').replace(chr(10), '<br>')}</p>
            <h2>Skills</h2>
            <p>{user_data.get('skills', '').replace(chr(10), '<br>')}</p>
        </body>
        </html>
        """
        
        pdf_buffer = io.BytesIO()
        pisa.CreatePDF(simple_html, dest=pdf_buffer)
        pdf_buffer.seek(0)
        return pdf_buffer
