import logging
from flask import Flask, jsonify, render_template

from backend.config import config
from backend.app.utils.errors import ValidationError, InferenceError

def configure_logging(app):
    """Configures application-wide logging."""
    log_level = logging.DEBUG if app.config['DEBUG'] else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
def register_error_handlers(app):
    """Register centralized error handlers."""
    
    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        app.logger.warning(f"Validation Error: {error.message}")
        # Could return JSON, but the UI might expect a template since it's an HTML form submission.
        # However, for a true API, JSON is better. Since this is an HTML form, we'll return the error as JSON 
        # because the original app didn't have a template for this. Returning 400 is strictly correct.
        return jsonify(error.to_dict()), error.code
        
    @app.errorhandler(InferenceError)
    def handle_inference_error(error):
        app.logger.error(f"Inference Error: {error.message}", exc_info=True)
        return jsonify(error.to_dict()), error.code
        
    from werkzeug.exceptions import HTTPException
    
    @app.errorhandler(Exception)
    def handle_generic_exception(error):
        if isinstance(error, HTTPException):
            return error
            
        app.logger.error(f"Unhandled Exception: {str(error)}", exc_info=True)
        # Never leak stack trace to user
        return jsonify({
            'error': {
                'code': 'INTERNAL_SERVER_ERROR',
                'message': 'An unexpected error occurred.'
            }
        }), 500

def register_blueprints(app):
    """Register Flask blueprints."""
    from backend.app.routes.main import main_bp
    from backend.app.routes.prediction import predict_bp
    from backend.app.routes.roadmap import roadmap_bp
    from backend.app.routes.resume import resume_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(predict_bp)
    app.register_blueprint(roadmap_bp)
    app.register_blueprint(resume_bp)

def create_app(config_name='default'):
    """Flask application factory."""
    app = Flask(
        __name__,
        template_folder='../../templates',
        static_folder='../../static'
    )
    
    # Load configuration
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    configure_logging(app)
    register_error_handlers(app)
    register_blueprints(app)
    
    app.logger.info(f"SkillNet application started with config: {config_name}")
    
    return app
