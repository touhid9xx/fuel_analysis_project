# api/app.py
from flask import Flask, jsonify
from flask_cors import CORS
from datetime import datetime
import sys
from pathlib import Path

# Add current directory to path
current_dir = Path(__file__).parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

from config import Config, config
from utils.logging import logger
from services.model_loader import model_loader

# Import blueprints
from routes.health import health_bp
from routes.predict import predict_bp
from routes.query import query_bp
from routes.analysis import analysis_bp

def create_app(config_name='default'):
    """Application factory pattern"""
    
    # Create app
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Configure CORS
    CORS(app, origins=Config.CORS_ORIGINS, supports_credentials=True)
    
    # Register blueprints
    app.register_blueprint(health_bp, url_prefix='/api')
    app.register_blueprint(predict_bp, url_prefix='/api')
    app.register_blueprint(query_bp, url_prefix='/api')
    app.register_blueprint(analysis_bp, url_prefix='/api')
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'success': False,
            'error': 'Not Found',
            'message': 'The requested endpoint does not exist',
            'timestamp': datetime.now().isoformat()
        }), 404
    
    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            'success': False,
            'error': 'Method Not Allowed',
            'message': 'HTTP method not allowed for this endpoint',
            'timestamp': datetime.now().isoformat()
        }), 405
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Internal server error: {str(error)}")
        return jsonify({
            'success': False,
            'error': 'Internal Server Error',
            'message': 'An unexpected error occurred',
            'timestamp': datetime.now().isoformat()
        }), 500
    
    # Root endpoint
    @app.route('/', methods=['GET'])
    def root():
        return jsonify({
            'name': Config.API_TITLE,
            'version': Config.API_VERSION,
            'status': 'running',
            'endpoints': {
                'health': '/api/health',
                'ready': '/api/ready',
                'predict': '/api/predict',
                'predict_multi': '/api/predict/multi',
                'models': '/api/models',
                'query': '/api/query',
                'validate_query': '/api/query/validate',
                'examples': '/api/query/examples',
                'elasticity': '/api/analysis/elasticity',
                'lag': '/api/analysis/lag',
                'sensitivity': '/api/analysis/sensitivity'
            },
            'timestamp': datetime.now().isoformat()
        })
    
    # Log startup
    logger.info(f"🚀 {Config.API_TITLE} v{Config.API_VERSION} started")
    logger.info(f"📊 Models loaded: {len(model_loader.models)}")
    logger.info(f"📍 CORS origins: {Config.CORS_ORIGINS}")
    
    return app

# Create app instance
app = create_app('development')

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )