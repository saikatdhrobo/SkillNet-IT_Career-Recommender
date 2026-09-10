from flask import Blueprint, render_template, request, send_file, jsonify
import logging
from io import BytesIO

from backend.app.services.resume_service import resume_service
from backend.app.schemas.resume import ParsedResume
from backend.app.services.resume_analyzer import resume_analyzer

resume_bp = Blueprint('resume', __name__)
logger = logging.getLogger(__name__)

@resume_bp.route('/resume')
def resume_form():
    return render_template('resume_form.html')

def _parse_resume_from_request() -> ParsedResume:
    """Helper to consistently parse resume fields from JSON or Form Data."""
    data = request.json if request.is_json else request.form
    return ParsedResume(
        name=data.get('name', ''),
        email=data.get('email', ''),
        phone=data.get('phone', ''),
        summary=data.get('summary', ''),
        experience=data.get('experience', ''),
        education=data.get('education', ''),
        skills=data.get('skills', ''),
        projects=data.get('projects', '')
    )

@resume_bp.route('/analyze_resume', methods=['POST'])
def analyze_resume():
    logger.info("Resume analysis requested")
    try:
        resume = _parse_resume_from_request()
        target_career = None
        if request.is_json:
            target_career = request.json.get('target_career')
        else:
            target_career = request.form.get('target_career')
            
        analysis = resume_analyzer.analyze_resume(resume, target_career)
        
        if request.is_json or request.headers.get('Accept') == 'application/json':
            return jsonify(analysis.to_dict())
        else:
            return render_template('analyze_resume_result.html', analysis=analysis)
    except Exception as e:
        logger.error(f"Failed to analyze resume: {str(e)}", exc_info=True)
        return jsonify({"error": "Failed to analyze resume", "details": str(e)}), 500

@resume_bp.route('/generate_resume', methods=['POST'])
def generate_resume():
    logger.info("Resume generation requested")
    
    # We still use dict for generate_resume to keep backward compatibility with resume_builder
    data = request.json if request.is_json else request.form
    user_data = {
        'name': data.get('name'),
        'email': data.get('email'),
        'phone': data.get('phone'),
        'address': data.get('address'),
        'summary': data.get('summary'),
        'experience': data.get('experience'),
        'education': data.get('education'),
        'skills': data.get('skills'),
        'projects': data.get('projects')
    }
    
    try:
        pdf_buffer = resume_service.generate_resume_pdf(user_data)
        
        return send_file(
            pdf_buffer,
            as_attachment=True,
            download_name=f"{user_data.get('name', 'User')}_resume.pdf",
            mimetype='application/pdf'
        )
    except Exception as e:
        logger.error(f"PDF generation failed: {str(e)}", exc_info=True)
        return jsonify({"error": "Failed to generate PDF"}), 500
