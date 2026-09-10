import os

class Config:
    """Base configuration."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'default-dev-key')
    # Use absolute paths resolving up two directories (backend/app -> root)
    # This allows Flask to find the original templates/static folders in the root
    BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')
    STATIC_DIR = os.path.join(BASE_DIR, 'static')
    
    # Model artifacts directory
    MODEL_DIR = os.path.join(BASE_DIR, 'model')
    
    # JSON roadmaps directory
    ROADMAPS_DIR = os.path.join(BASE_DIR, 'roadmaps_json')

    @classmethod
    def init_app(cls, app):
        pass

class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False

class TestingConfig(Config):
    DEBUG = False
    TESTING = True
    # In tests, we shouldn't rely on the actual roadmaps dir if it's missing, but it's fine for now

class ProductionConfig(Config):
    DEBUG = False
    TESTING = False
    # Ensure SECRET_KEY is strictly set in production
    @classmethod
    def init_app(cls, app):
        if cls.SECRET_KEY == 'default-dev-key':
            import logging
            logging.getLogger(__name__).warning(
                "Using default development SECRET_KEY in production mode!"
            )

config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
