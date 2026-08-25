# api/routes/analysis.py
from flask import Blueprint, request, jsonify
import pandas as pd
import numpy as np
from datetime import datetime
import sys
from pathlib import Path

# Add parent directory to path
current_dir = Path(__file__).parent.parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

from utils.logging import logger
from utils.validators import ResponseFormatter

analysis_bp = Blueprint('analysis', __name__)

@analysis_bp.route('/analysis/elasticity', methods=['POST'])
def get_elasticity():
    """Calculate elasticity between oil prices and spending"""
    try:
        data = request.get_json()
        income_group = data.get('income_group', 'lowest')
        category = data.get('category', 'transport')
        
        # Sample elasticity calculation
        # In production, this would use the trained model
        elasticity = {
            'lowest': {'transport': 0.82, 'food': 0.45, 'housing': 0.31, 'utilities': 0.67},
            'middle': {'transport': 0.45, 'food': 0.28, 'housing': 0.19, 'utilities': 0.38},
            'highest': {'transport': 0.25, 'food': 0.15, 'housing': 0.10, 'utilities': 0.21}
        }
        
        result = elasticity.get(income_group, elasticity['lowest']).get(category, 0.5)
        
        return jsonify(ResponseFormatter.success(
            {
                'income_group': income_group,
                'category': category,
                'elasticity': result,
                'interpretation': f'A 1% increase in oil prices leads to a {result:.2f}% change in {category} spending'
            },
            'Elasticity calculated'
        )), 200
        
    except Exception as e:
        logger.error(f"❌ Elasticity calculation error: {str(e)}")
        return jsonify(ResponseFormatter.error(
            'Elasticity calculation failed',
            str(e)
        )), 500

@analysis_bp.route('/analysis/lag', methods=['POST'])
def get_lag_effect():
    """Calculate lag effect between oil prices and spending"""
    try:
        data = request.get_json()
        category = data.get('category', 'transport')
        
        # Sample lag effects
        lags = {
            'transport': {'lag_months': 3, 'strength': 0.7},
            'food': {'lag_months': 4, 'strength': 0.4},
            'housing': {'lag_months': 6, 'strength': 0.3},
            'utilities': {'lag_months': 2, 'strength': 0.8},
            'fuel': {'lag_months': 1, 'strength': 0.9}
        }
        
        result = lags.get(category, {'lag_months': 3, 'strength': 0.5})
        
        return jsonify(ResponseFormatter.success(
            {
                'category': category,
                'lag_months': result['lag_months'],
                'strength': result['strength'],
                'interpretation': f'Oil price changes affect {category} spending after {result["lag_months"]} months'
            },
            'Lag effect calculated'
        )), 200
        
    except Exception as e:
        logger.error(f"❌ Lag effect calculation error: {str(e)}")
        return jsonify(ResponseFormatter.error(
            'Lag effect calculation failed',
            str(e)
        )), 500

@analysis_bp.route('/analysis/sensitivity', methods=['GET'])
def get_sensitivity_summary():
    """Get sensitivity summary for all categories and income groups"""
    try:
        # Sample sensitivity data
        categories = ['transport', 'food', 'housing', 'utilities', 'fuel']
        income_groups = ['lowest', 'middle', 'highest']
        
        sensitivity = {}
        for income in income_groups:
            sensitivity[income] = {}
            for category in categories:
                if income == 'lowest':
                    sensitivity[income][category] = round(np.random.uniform(0.3, 0.9), 2)
                elif income == 'middle':
                    sensitivity[income][category] = round(np.random.uniform(0.2, 0.6), 2)
                else:
                    sensitivity[income][category] = round(np.random.uniform(0.1, 0.4), 2)
        
        return jsonify(ResponseFormatter.success(
            {
                'sensitivity_matrix': sensitivity,
                'categories': categories,
                'income_groups': income_groups
            },
            'Sensitivity summary generated'
        )), 200
        
    except Exception as e:
        logger.error(f"❌ Sensitivity summary error: {str(e)}")
        return jsonify(ResponseFormatter.error(
            'Sensitivity summary failed',
            str(e)
        )), 500