# api/routes/health.py
from flask import Blueprint, jsonify
from datetime import datetime
import sys
from pathlib import Path

# Add parent directory to path
current_dir = Path(__file__).parent.parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

from utils.logging import logger

health_bp = Blueprint('health', __name__)

@health_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    logger.info("Health check requested")
    
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'Oil Price Impact API',
        'version': '1.0.0'
    }), 200

@health_bp.route('/ready', methods=['GET'])
def readiness_check():
    """Readiness check endpoint"""
    logger.info("Readiness check requested")
    
    # Check if models are loaded
    from services.model_loader import model_loader
    models_loaded = len(model_loader.models) > 0
    
    return jsonify({
        'ready': models_loaded,
        'models_loaded': models_loaded,
        'model_count': len(model_loader.models) if models_loaded else 0,
        'timestamp': datetime.now().isoformat()
    }), 200 if models_loaded else 503