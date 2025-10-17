"""
Main Flask application for LLM Code Deployment project.
"""

import logging
import sys
import os

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from flask import Flask, request, jsonify
from config.settings import Config
from src.api.handlers import TaskHandler
from src.utils.logger import setup_logger

# Setup logging
setup_logger()
logger = logging.getLogger(__name__)

def create_app():
    """Create and configure Flask application."""
    app = Flask(__name__)
    
    # Validate configuration
    try:
        Config.validate()
        logger.info("Configuration validated successfully")
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)
    
    # Initialize task handler
    task_handler = TaskHandler()
    
    @app.route('/health', methods=['GET'])
    def health():
        """Health check endpoint."""
        return jsonify({"status": "healthy", "service": "llm-code-deployment"}), 200
    
    @app.route('/api/deploy', methods=['POST'])
    def deploy():
        """
        Main deployment endpoint that handles task requests.
        Expects JSON payload with email, secret, task, round, nonce, brief, checks, evaluation_url, attachments.
        """
        try:
            # Validate request content type
            if not request.is_json:
                return jsonify({"error": "Content-Type must be application/json"}), 400
            
            data = request.get_json()
            
            # Validate required fields
            required_fields = ['email', 'secret', 'task', 'round', 'nonce', 'brief', 'checks', 'evaluation_url']
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                return jsonify({
                    "error": "Missing required fields", 
                    "missing_fields": missing_fields
                }), 400
            
            # Verify secret
            if data['secret'] != Config.SECRET_KEY:
                logger.warning(f"Invalid secret provided for email: {data.get('email')}")
                return jsonify({"error": "Invalid secret"}), 401
            
            # Process the task
            result = task_handler.process_task(data)
            
            if result['success']:
                return jsonify({
                    "status": "success",
                    "message": "Task processed successfully",
                    "task_id": data['task'],
                    "round": data['round']
                }), 200
            else:
                logger.error(f"Task processing failed: {result['error']}")
                return jsonify({
                    "status": "error",
                    "message": result['error']
                }), 500
                
        except Exception as e:
            logger.exception("Unexpected error in deploy endpoint")
            return jsonify({
                "status": "error",
                "message": "Internal server error"
            }), 500
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Endpoint not found"}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.exception("Internal server error")
        return jsonify({"error": "Internal server error"}), 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    logger.info(f"Starting LLM Code Deployment server on port {Config.PORT}")
    app.run(host='0.0.0.0', port=Config.PORT, debug=Config.DEBUG)