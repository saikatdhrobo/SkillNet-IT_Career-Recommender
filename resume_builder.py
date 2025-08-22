# resume_builder.py
from io import BytesIO

class ResumeGenerator:
    def __init__(self):
        pass

    def generate_html(self, user_data: dict) -> str:
        """Generate resume as an HTML string (no PDF)."""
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
                <h1>{user_data.get("name", "Your Name")}</h1>
                <p><b>Email:</b> {user_data.get("email", "")}</p>
                <p><b>Phone:</b> {user_data.get("phone", "")}</p>
                <p><b>Address:</b> {user_data.get("address", "")}</p>

                <div class="section">
                    <h2>Summary</h2>
                    <p>{user_data.get("summary", "")}</p>
                </div>
                <div class="section">
                    <h2>Experience</h2>
                    <p>{user_data.get("experience", "")}</p>
                </div>
                <div class="section">
                    <h2>Education</h2>
                    <p>{user_data.get("education", "")}</p>
                </div>
                <div class="section">
                    <h2>Skills</h2>
                    <p>{user_data.get("skills", "")}</p>
                </div>
                <div class="section">
                    <h2>Projects</h2>
                    <p>{user_data.get("projects", "")}</p>
                </div>
            </div>
        </body>
        </html>
        """
        return html

    def generate_buffer(self, user_data: dict) -> BytesIO:
        """Return resume HTML as a BytesIO buffer (to keep API same as PDF)."""
        html_content = self.generate_html(user_data)
        buffer = BytesIO(html_content.encode("utf-8"))
        buffer.seek(0)
        return buffer
