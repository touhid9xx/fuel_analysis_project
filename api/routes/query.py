# api/routes/query.py
from flask import Blueprint, request, jsonify
import sys
from pathlib import Path

# Add parent directory to path
current_dir = Path(__file__).parent.parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

from services.query_processor import query_processor
from utils.logging import logger
from utils.validators import ResponseFormatter, QueryValidator

query_bp = Blueprint('query', __name__)

@query_bp.route('/query', methods=['POST'])
def process_query():
    """Process natural language query"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify(ResponseFormatter.error(
                'No data provided',
                'Please provide a query'
            )), 400
        
        query = data.get('query', '')
        
        if not query:
            return jsonify(ResponseFormatter.error(
                'No query provided',
                'Please provide a natural language query'
            )), 400
        
        # Validate query
        validation = QueryValidator.validate_query(query)
        if not validation['valid']:
            return jsonify(ResponseFormatter.error(
                'Invalid query',
                validation['error']
            )), 400
        
        # Process query
        result = query_processor.process_query(query)
        
        if not result['success']:
            return jsonify(ResponseFormatter.error(
                'Query processing failed',
                result.get('error', 'Unknown error')
            )), 500
        
        logger.info(f"✅ Query processed: {query[:50]}...")
        
        return jsonify(ResponseFormatter.success(
            result,
            'Query processed successfully'
        )), 200
        
    except Exception as e:
        logger.error(f"❌ Query processing error: {str(e)}")
        return jsonify(ResponseFormatter.error(
            'Query processing failed',
            str(e)
        )), 500

@query_bp.route('/query/validate', methods=['POST'])
def validate_query():
    """Validate natural language query without processing"""
    try:
        data = request.get_json()
        query = data.get('query', '') if data else ''
        
        validation = QueryValidator.validate_query(query)
        
        return jsonify(ResponseFormatter.success(
            validation,
            'Query validated'
        )), 200
        
    except Exception as e:
        logger.error(f"❌ Query validation error: {str(e)}")
        return jsonify(ResponseFormatter.error(
            'Query validation failed',
            str(e)
        )), 500

@query_bp.route('/query/examples', methods=['GET'])
def get_example_queries():
    """Get example queries for testing"""
    examples = [
        "Show me how oil price changes affect low-income transport spending",
        "Compare low and middle-income household spending on food",
        "What's the impact of oil on utilities spending for middle-income families?",
        "Forecast household spending for 2026 based on oil trends",
        "Show the relationship between oil prices and petrol prices over time",
        "How sensitive is fuel spending to oil price changes for low-income households?",
        "Compare spending patterns across income groups for transport",
        "What's the lag between oil price changes and household spending adjustments?",
        "Show me the trend of housing costs for middle-income families",
        "How does oil price volatility affect food spending?"
    ]
    
    return jsonify(ResponseFormatter.success(
        {'examples': examples},
        f'{len(examples)} example queries provided'
    )), 200