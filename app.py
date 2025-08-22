from flask import Flask, render_template, request, jsonify, redirect, url_for, send_file
import json
import os
import pandas as pd
import joblib
import numpy as np
from datetime import datetime
import io
from xhtml2pdf import pisa
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from resume_builder import ResumeGenerator

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Load ML model components
model = joblib.load('model/job_recommendation_model.pkl')
scaler = joblib.load('model/scaler.pkl')
label_encoder = joblib.load('model/label_encoder.pkl')

# Initialize resume generator
resume_gen = ResumeGenerator()

# Skill lists
SKILLS = [
    'Database Fundamentals', 'Computer Architecture', 'Distributed Computing Systems',
    'Cyber Security', 'Networking', 'Software Development', 'Programming Skills',
    'Project Management', 'Computer Forensics Fundamentals', 'Technical Communication',
    'AI ML', 'Software Engineering', 'Business Analysis', 'Communication Skills',
    'Data Science', 'Troubleshooting Skills', 'Graphics Designing'
]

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

REVERSE_SKILL_LEVELS = {v.lower(): k for k, v in SKILL_LEVELS.items()}

role_interest_map = {
    'data': ['Data Scientist', 'Data Analyst', 'Database Administrator', 'Business Analyst', 'SQL Expert', 'BI Developer'],
    'ai': ['AI ML Specialist', 'Data Scientist', 'Machine Learning Engineer'],
    'ml': ['AI ML Specialist', 'Data Scientist', 'Machine Learning Engineer'],
    'software': ['Software Developer', 'Software Tester', 'Full Stack Developer', 'Backend Developer'],
    'api': ['API Specialist', 'Backend Developer'],
    'project': ['Project Manager', 'Product Manager', 'Business Analyst'],
    'security': ['Cyber Security Specialist', 'Information Security Specialist', 'Penetration Tester'],
    'network': ['Networking Engineer', 'System Administrator', 'Cloud Engineer'],
    'writing': ['Technical Writer', 'Documentation Specialist'],
    'support': ['Application Support Engineer', 'Helpdesk Engineer', 'Technical Support Specialist'],
    'business': ['Business Analyst', 'Product Manager'],
    'graphics': ['Graphics Designer', 'UI/UX Designer'],
    'hardware': ['Hardware Engineer', 'Embedded Systems Engineer'],
    'customer': ['Customer Service Executive']
}
all_roles = list(set(sum(role_interest_map.values(), [])))


def analyze_prediction(skill_values, skill_names):
    analysis = {
        'strengths': [],
        'improvements': [],
        'recommendations': []
    }

    for i, (skill, value) in enumerate(zip(skill_names, skill_values)):
        if value >= 5:
            analysis['strengths'].append(f"{skill} (Level {value})")
        elif value <= 2 and value > 0:
            analysis['improvements'].append(f"{skill} (Level {value})")

    if analysis['improvements']:
        analysis['recommendations'].append("Focus on improving your weaker skills through online courses and practice")

    if len(analysis['strengths']) > 5:
        analysis['recommendations'].append("You have strong technical skills - consider leadership or specialized roles")

    return analysis


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/skills')
def skills_form():
    return render_template('skills_form.html', skills=SKILLS, skill_levels=SKILL_LEVELS)


@app.route('/preview', methods=['POST'])
def preview():
    skill_data = {}
    for skill in SKILLS:
        skill_key = skill.lower().replace(' ', '_')
        skill_data[skill] = int(request.form.get(skill_key, 0))
    return render_template('preview.html', skill_data=skill_data, skill_levels=SKILL_LEVELS)


@app.route('/predict', methods=['POST'])
def predict():
    skill_values = []
    skill_names = []
    skill_data_dict = {}

    for skill in SKILLS:
        skill_key = skill.lower().replace(' ', '_')
        value = int(request.form.get(skill_key, 0))
        skill_values.append(value)
        skill_names.append(skill)
        skill_data_dict[skill] = value

    print(f"Received skill values: {skill_values}")

    try:
        input_array = np.array(skill_values).reshape(1, -1)
        scaled_input = scaler.transform(input_array)
        probabilities = model.predict_proba(scaled_input)[0]
        top_indices = np.argsort(probabilities)[::-1][:3]

        predictions = []
        for rank, idx in enumerate(top_indices, start=1):
            job = label_encoder.inverse_transform([idx])[0]
            match_percentage = round(probabilities[idx] * 100, 2)
            predictions.append({
                'rank': rank,
                'career': job,
                'match_percentage': match_percentage
            })

        print(f"Generated dynamic predictions: {predictions}")

    except Exception as e:
        print(f"Error in prediction: {e}")
        predictions = [
            {'rank': 1, 'career': 'Software Developer', 'match_percentage': 75.0},
            {'rank': 2, 'career': 'Data Analyst', 'match_percentage': 68.0},
            {'rank': 3, 'career': 'Network Administrator', 'match_percentage': 62.0}
        ]

    try:
        analysis = analyze_prediction(skill_values, skill_names)
    except Exception as e:
        print(f"Error in analysis: {e}")
        analysis = {
            'strengths': ['Technical Skills', 'Problem Solving'],
            'improvements': ['Communication', 'Project Management'],
            'recommendations': ['Focus on building practical projects', 'Improve soft skills through practice']
        }

    return render_template('result.html', predictions=predictions, analysis=analysis, skill_data=skill_data_dict)


@app.route('/roadmap/<role>')
def roadmap(role):
    try:
        roadmap_file = f'roadmaps_json/{role.lower().replace(" ", "_")}.json'
        if os.path.exists(roadmap_file):
            with open(roadmap_file, 'r') as f:
                roadmap_data = json.load(f)
        else:
            roadmap_data = get_default_roadmap(role)
        return render_template('roadmap.html', roadmap=roadmap_data, role=role)
    except Exception as e:
        return render_template('roadmap.html', roadmap=get_default_roadmap(role), role=role)


@app.route('/roadmap_selector')
def roadmap_selector():
    roadmaps = []
    roadmap_dir = 'roadmaps_json'

    if os.path.exists(roadmap_dir):
        for filename in os.listdir(roadmap_dir):
            if filename.endswith('.json'):
                role_name = filename.replace('.json', '').replace('_', ' ').title()
                with open(os.path.join(roadmap_dir, filename), 'r') as f:
                    roadmap_data = json.load(f)
                roadmaps.append({
                    'name': role_name,
                    'slug': filename.replace('.json', ''),
                    'domain': roadmap_data.get('domain', get_domain_for_role(role_name))
                })
    else:
        roadmaps = get_default_roadmaps()

    return render_template('roadmap_selector.html', roadmaps=roadmaps)


@app.route('/resume')
def resume_form():
    return render_template('resume_form.html')


@app.route('/generate_resume', methods=['POST'])
def generate_resume():
    user_data = {
        'name': request.form.get('name'),
        'email': request.form.get('email'),
        'phone': request.form.get('phone'),
        'address': request.form.get('address'),
        'summary': request.form.get('summary'),
        'experience': request.form.get('experience'),
        'education': request.form.get('education'),
        'skills': request.form.get('skills'),
        'projects': request.form.get('projects')
    }
    pdf_buffer = resume_gen.generate_pdf(user_data)
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=f"{user_data['name']}_resume.pdf",
        mimetype='application/pdf'
    )


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/faq')
def faq():
    return render_template('faq.html')


@app.route('/contact')
def contact():
    return render_template('contact.html')


@app.route('/terms')
def terms():
    return render_template('terms.html')


@app.route('/disclaimer')
def disclaimer():
    return render_template('disclaimer.html')


def suggest_roles_from_interest(interest_text):
    interest = interest_text.lower()
    matched_roles = []

    for keyword, roles in role_interest_map.items():
        if keyword in interest:
            matched_roles.extend(roles)

    if not matched_roles:
        tfidf = TfidfVectorizer().fit_transform([interest] + all_roles)
        cosine_scores = cosine_similarity(tfidf[0:1], tfidf[1:]).flatten()
        best_matches = [all_roles[i] for i in cosine_scores.argsort()[-5:][::-1]]
        matched_roles = best_matches

    return matched_roles


def get_default_roadmaps():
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


def get_domain_for_role(role_name):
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


if __name__ == '__main__':
    app.run(debug=True)
