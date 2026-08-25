# api/utils/validators.py
import re
from typing import Dict, Any, Optional
from datetime import datetime
import sys
from pathlib import Path

# Add parent directory to path
current_dir = Path(__file__).parent.parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

from utils.logging import logger

class QueryValidator:
    """Validate incoming queries and requests"""
    
    @staticmethod
    def validate_query(query: str) -> Dict[str, Any]:
        """
        Validate and parse natural language query
        
        Returns:
            Dict with validation status and parsed components
        """
        result = {
            'valid': False,
            'error': None,
            'query': query,
            'parsed': {}
        }
        
        # Check if query is empty
        if not query or not query.strip():
            result['error'] = 'Query cannot be empty'
            return result
        
        # Check length
        if len(query) > 500:
            result['error'] = f'Query exceeds maximum length of 500 characters (got {len(query)})'
            return result
        
        # Clean query
        query = query.strip()
        result['parsed']['original'] = query
        result['parsed']['cleaned'] = query.lower()
        
        # Extract key components
        result['parsed']['components'] = QueryValidator._extract_components(query)
        
        result['valid'] = True
        return result
    
    @staticmethod
    def _extract_components(query: str) -> Dict[str, str]:
        """Extract key components from query"""
        components = {}
        query_lower = query.lower()
        
        # Income groups
        income_patterns = {
            'low_income': r'(low|lower|bottom|poorest|lowest).*(income|earning|20%|percent)',
            'middle_income': r'(middle|medium|moderate).*(income|earning|40%|percent)',
            'high_income': r'(high|higher|top|richest|highest).*(income|earning|20%|percent)'
        }
        
        for key, pattern in income_patterns.items():
            if re.search(pattern, query_lower):
                components['income_group'] = key.replace('_income', '')
                break
        
        # Categories
        category_patterns = {
            'transport': r'(transport|travel|commute|car|vehicle)',
            'food': r'(food|grocery|eating|meal|restaurant)',
            'housing': r'(housing|house|home|rent|mortgage)',
            'utilities': r'(utility|electric|gas|water|heating)',
            'fuel': r'(fuel|petrol|diesel|gasoline|oil)',
            'clothing': r'(clothing|cloth|apparel|fashion)',
            'health': r'(health|medical|hospital|doctor)'
        }
        
        for key, pattern in category_patterns.items():
            if re.search(pattern, query_lower):
                components['category'] = key
                break
        
        # Timeframes
        timeframe_patterns = {
            'short_term': r'(day|week|month|short term|recent)',
            'medium_term': r'(quarter|6 month|medium term|year)',
            'long_term': r'(year|long term|trend|historical)'
        }
        
        for key, pattern in timeframe_patterns.items():
            if re.search(pattern, query_lower):
                components['timeframe'] = key
                break
        
        # Chart types
        chart_patterns = {
            'trend': r'(trend|over time|historical|time series)',
            'comparison': r'(compare|comparison|versus|vs|against)',
            'impact': r'(impact|effect|influence|affect)',
            'forecast': r'(forecast|predict|future|projection)',
            'sensitivity': r'(sensitivity|elasticity|reaction|response)'
        }
        
        for key, pattern in chart_patterns.items():
            if re.search(pattern, query_lower):
                components['chart_type'] = key
                break
        
        # Metrics
        metric_patterns = {
            'spending': r'(spending|expenditure|expense|cost)',
            'price': r'(price|cost|value)',
            'elasticity': r'(elasticity|sensitivity|impact)'
        }
        
        for key, pattern in metric_patterns.items():
            if re.search(pattern, query_lower):
                components['metric'] = key
                break
        
        return components
    
    @staticmethod
    def validate_income_group(group: str) -> bool:
        """Validate income group parameter"""
        valid_groups = ['lowest', 'second', 'middle', 'fourth', 'highest']
        return group.lower() in valid_groups
    
    @staticmethod
    def validate_category(category: str) -> bool:
        """Validate category parameter"""
        valid_categories = ['transport', 'food', 'housing', 'utilities', 'fuel', 
                           'clothing', 'health', 'education', 'recreation']
        return category.lower() in valid_categories

class ResponseFormatter:
    """Format API responses"""
    
    @staticmethod
    def success(data: Any, message: str = "Success", status_code: int = 200) -> Dict:
        """Format success response"""
        return {
            'success': True,
            'status_code': status_code,
            'message': message,
            'data': data,
            'timestamp': datetime.now().isoformat()
        }
    
    @staticmethod
    def error(error: str, message: str = "Error", status_code: int = 400) -> Dict:
        """Format error response"""
        return {
            'success': False,
            'status_code': status_code,
            'error': error,
            'message': message,
            'timestamp': datetime.now().isoformat()
        }