import os
from datetime import timedelta

class Config:
    """Base configuration"""
    DEBUG = False
    TESTING = False
    FLASK_ENV = "production"
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-key-change-in-production"
    
    # Session configuration
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    
    # BERT Model configuration
    MODEL_NAME = "deepset/roberta-base-squad2"  # Free, high-quality QA model
    MAX_SEQ_LENGTH = 384
    DOC_STRIDE = 128
    
    # Logging
    LOG_FILE = os.path.join("logs", "app.log")
    LOG_LEVEL = "INFO"

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    FLASK_ENV = "development"
    SESSION_COOKIE_SECURE = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    FLASK_ENV = "production"

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True

# Load config based on environment
config_name = os.environ.get("FLASK_ENV", "development")
if config_name == "production":
    config = ProductionConfig
elif config_name == "testing":
    config = TestingConfig
else:
    config = DevelopmentConfig
