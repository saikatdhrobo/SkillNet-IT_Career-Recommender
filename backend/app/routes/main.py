from flask import Blueprint, render_template

from backend.app.schemas.prediction import EXPECTED_SKILLS
from backend.app.services.ml_service import ml_service

main_bp = Blueprint('main', __name__)

# Defines the textual representations for the 0-7 integer skill scale
SKILL_LEVELS = {
    0: 'Not Interested',
    1: 'Poor',
    2: 'Beginner',
    3: 'Average',
    4: 'Intermediate',
    5: 'Advanced',
    6: 'Professional',
    7: 'Excellent'
}

import os
from flask import send_from_directory, current_app

@main_bp.route('/favicon.ico')
def favicon():
    return '', 204

@main_bp.route('/')
def index():
    return render_template('index.html')

@main_bp.route('/skills')
def skills_form():
    # Pass the EXPECTED_SKILLS to the template as it drives the UI form
    return render_template('skills_form.html', skills=EXPECTED_SKILLS, skill_levels=SKILL_LEVELS)

@main_bp.route('/about')
def about():
    return render_template('about.html')

@main_bp.route('/faq')
def faq():
    return render_template('faq.html')

@main_bp.route('/contact')
def contact():
    return render_template('contact.html')

@main_bp.route('/terms')
def terms():
    return render_template('terms.html')

@main_bp.route('/disclaimer')
def disclaimer():
    return render_template('disclaimer.html')
