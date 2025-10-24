import os

class Config:
    """Base configuration"""
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-123-change-in-production'
    DEBUG = os.environ.get('DEBUG', 'True').lower() == 'true'
    
    # File upload settings
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'app', 'static', 'uploads')
    REDACTED_FOLDER = os.path.join(BASE_DIR, 'app', 'static', 'redacted')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # Allowed file extensions
    ALLOWED_EXTENSIONS = {
        'pdf': ['pdf'],
        'images': ['png', 'jpg', 'jpeg', 'jfif', 'webp']
    }
    
    # OCR Configuration
    TESSERACT_CONFIG = r'--oem 3 --psm 6'
    TESSERACT_TIMEOUT = 30  # seconds
    
    # Logging configuration
    LOG_FILE = os.path.join(BASE_DIR, 'redaction_logs.json')
    MAX_LOG_ENTRIES = 1000
    
    # Redaction settings
    REDACTION_CHAR = '█'
    MIN_CONFIDENCE_THRESHOLD = 0.6

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'prod-secret-key-change-me'

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True

def get_config(config_name=None):
    """Get configuration class based on environment"""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    config_mapping = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'testing': TestingConfig
    }
    
    return config_mapping.get(config_name, DevelopmentConfig)