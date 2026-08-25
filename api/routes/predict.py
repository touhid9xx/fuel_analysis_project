# api/routes/predict.py
from flask import Blueprint, request, jsonify
import sys
from pathlib import Path

# Add parent directory to path
current_dir = Path(__file__).parent.parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

from services.model_loader import model_loader
from utils.logging import logger
from utils.validators import ResponseFormatter

predict_bp = Blueprint('predict', __name__)

@predict_bp.route('/predict', methods=['POST'])
def predict():
    """Make prediction using trained models"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify(ResponseFormatter.error(
                'No data provided',
                'Please provide input features'
            )), 400
        
        # Extract features
        features = data.get('features', {})
        model_name = data.get('model', 'best')
        
        if not features:
            return jsonify(ResponseFormatter.error(
                'No features provided',
                'Please provide feature values'
            )), 400
        
        # Make prediction
        result = model_loader.predict(features, model_name)
        
        logger.info(f"✅ Prediction successful using {model_name}")
        
        return jsonify(ResponseFormatter.success(
            result,
            f'Prediction successful using {model_name}'
        )), 200
        
    except Exception as e:
        logger.error(f"❌ Prediction error: {str(e)}")
        return jsonify(ResponseFormatter.error(
            'Prediction failed',
            str(e)
        )), 500

@predict_bp.route('/predict/multi', methods=['POST'])
def predict_multi():
    """Make predictions using all models"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify(ResponseFormatter.error(
                'No data provided',
                'Please provide input features'
            )), 400
        
        features = data.get('features', {})
        
        if not features:
            return jsonify(ResponseFormatter.error(
                'No features provided',
                'Please provide feature values'
            )), 400
        
        # Make predictions
        results = model_loader.predict_multi_target(features)
        
        logger.info("✅ Multi-target prediction successful")
        
        return jsonify(ResponseFormatter.success(
            results,
            'Multi-target predictions successful'
        )), 200
        
    except Exception as e:
        logger.error(f"❌ Multi-prediction error: {str(e)}")
        return jsonify(ResponseFormatter.error(
            'Multi-prediction failed',
            str(e)
        )), 500

@predict_bp.route('/models', methods=['GET'])
def list_models():
    """List all available models"""
    try:
        model_info = model_loader.get_model_info()
        
        return jsonify(ResponseFormatter.success(
            model_info,
            f'{len(model_loader.models)} models available'
        )), 200
        
    except Exception as e:
        logger.error(f"❌ Error listing models: {str(e)}")
        return jsonify(ResponseFormatter.error(
            'Failed to list models',
            str(e)
        )), 500