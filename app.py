"""Main Flask Application"""

import logging
import os
from logging.handlers import RotatingFileHandler
from flask import Flask, render_template
from config import config
from routes import api_bp
from model import load_model
from routes.chat_api import chat_bp

def create_app():
    """Application factory"""
    app = Flask(__name__)
    app.config.from_object(config)
    
    # Setup logging
    setup_logging(app)
    
    # Load BERT model on startup
    try:
        logger = logging.getLogger(__name__)
        logger.info("Loading BERT model...")
        load_model(config.MODEL_NAME)
        logger.info("BERT model loaded successfully")
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.warning(f"Model loading delayed: {e}")
    
    # Register blueprints
    app.register_blueprint(api_bp)

    app.register_blueprint(chat_bp)
    
    # Routes
    @app.route("/")
    def index():
        """Main page"""
        return render_template("index.html")
    
    @app.route("/about")
    def about():
        """About page"""
        return render_template("index.html")  # Single page app
    
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404"""
        return render_template("index.html"), 404
    
    return app

def setup_logging(app):
    """Setup application logging"""
    
    # Create logs directory if it doesn't exist
    os.makedirs("logs", exist_ok=True)
    
    # Remove default handler
    app.logger.handlers.clear()
    
    # Create rotating file handler
    file_handler = RotatingFileHandler(
        app.config["LOG_FILE"],
        maxBytes=10485760,  # 10MB
        backupCount=10
    )
    
    # Create console handler
    console_handler = logging.StreamHandler()
    
    # Create formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # Add handlers
    app.logger.addHandler(file_handler)
    app.logger.addHandler(console_handler)
    
    # Set log level
    log_level = getattr(logging, app.config["LOG_LEVEL"])
    app.logger.setLevel(log_level)
    
    # Configure werkzeug logger
    logging.getLogger("werkzeug").setLevel(logging.INFO)
    logging.getLogger("werkzeug").addHandler(file_handler)

if __name__ == "__main__":
    app = create_app()
    app.run(debug=app.config["DEBUG"], host="0.0.0.0", port=5000)
