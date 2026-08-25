# api/services/query_processor.py
import re
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add parent directory to path
current_dir = Path(__file__).parent.parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

from utils.validators import QueryValidator
from utils.logging import logger
from services.model_loader import model_loader

class QueryProcessor:
    """Process natural language queries and generate responses"""
    
    def __init__(self):
        self.chart_types = {
            'trend': 'line',
            'comparison': 'bar',
            'impact': 'scatter',
            'forecast': 'line',
            'sensitivity': 'bar'
        }
        
        self.income_mapping = {
            'low': 'Lowest_20%',
            'lower': 'Lowest_20%',
            'middle': 'Middle_20%',
            'medium': 'Middle_20%',
            'high': 'Highest_20%',
            'higher': 'Highest_20%'
        }
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """
        Process natural language query and generate response
        
        Returns:
            Dict with chart data, analysis, and insights
        """
        try:
            # Validate query
            validation = QueryValidator.validate_query(query)
            if not validation['valid']:
                return {
                    'success': False,
                    'error': validation['error']
                }
            
            components = validation['parsed']['components']
            
            # Generate response based on query type
            chart_type = components.get('chart_type', 'trend')
            income_group = components.get('income_group', 'low')
            category = components.get('category', 'transport')
            timeframe = components.get('timeframe', 'medium_term')
            metric = components.get('metric', 'spending')
            
            # Generate chart data
            chart_data = self._generate_chart_data(chart_type, income_group, category, timeframe, metric)
            
            # Generate analysis
            analysis = self._generate_analysis(income_group, category, chart_data)
            
            # Generate insights
            insights = self._generate_insights(income_group, category, analysis)
            
            return {
                'success': True,
                'chart_data': chart_data,
                'analysis': analysis,
                'insights': insights,
                'query_components': components
            }
            
        except Exception as e:
            logger.error(f"❌ Query processing error: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _generate_chart_data(self, chart_type: str, income_group: str, 
                            category: str, timeframe: str, metric: str) -> Dict[str, Any]:
        """Generate chart data based on query parameters"""
        
        # Get actual income group
        income_group_clean = self.income_mapping.get(income_group, 'Lowest_20%')
        
        # Generate sample data (in production, this would query the database)
        years = [2020, 2021, 2022, 2023, 2024, 2025]
        
        # Base values
        base_values = {
            'transport': 25,
            'food': 45,
            'housing': 60,
            'utilities': 30,
            'fuel': 15
        }
        
        base = base_values.get(category, 30)
        
        # Income group multiplier
        multipliers = {
            'Lowest_20%': 0.6,
            'Middle_20%': 1.0,
            'Highest_20%': 1.7
        }
        
        multiplier = multipliers.get(income_group_clean, 1.0)
        
        # Generate data with oil price impact
        oil_prices = [450, 480, 520, 560, 510, 490]
        
        # Add synthetic data with trends
        if chart_type == 'trend':
            series = []
            for i, year in enumerate(years):
                base_value = base * multiplier
                # Add oil price impact
                oil_impact = (oil_prices[i] - 500) / 500 * 0.3
                value = base_value * (1 + oil_impact + np.random.randn() * 0.05)
                series.append(float(value))
            
            return {
                'type': 'line',
                'x': years,
                'series': [{
                    'name': f'{income_group_clean} {category} spending',
                    'data': series
                }],
                'title': f'{category.capitalize()} Spending Trend ({income_group_clean})'
            }
        
        elif chart_type == 'comparison':
            # Compare multiple income groups
            series = []
            for group in ['Lowest_20%', 'Middle_20%', 'Highest_20%']:
                group_mult = multipliers.get(group, 1.0)
                values = []
                for i, year in enumerate(years):
                    val = base * group_mult * (1 + np.random.randn() * 0.08)
                    values.append(float(val))
                series.append({
                    'name': group,
                    'data': values
                })
            
            return {
                'type': 'bar',
                'x': years,
                'series': series,
                'title': f'Comparison of {category} Spending by Income Group'
            }
        
        elif chart_type == 'impact':
            # Impact of oil on spending
            oil_prices = list(range(400, 701, 50))
            impact_data = []
            
            for oil_price in oil_prices:
                impact = (oil_price - 500) / 500 * 0.5 * multiplier
                impact_data.append(float(base * (1 + impact)))
            
            return {
                'type': 'scatter',
                'x': oil_prices,
                'y': impact_data,
                'title': f'Impact of Oil Price on {category} Spending',
                'x_label': 'Oil Price (£)',
                'y_label': f'Spending (£/week)'
            }
        
        elif chart_type == 'forecast':
            # Forecast future spending
            historical_years = [2020, 2021, 2022, 2023, 2024, 2025]
            forecast_years = [2026, 2027, 2028]
            all_years = historical_years + forecast_years
            
            historical_data = []
            for i, year in enumerate(historical_years):
                base_value = base * multiplier
                oil_impact = (oil_prices[i] - 500) / 500 * 0.3
                historical_data.append(float(base_value * (1 + oil_impact + np.random.randn() * 0.05)))
            
            # Simple forecast
            trend = np.polyfit(range(len(historical_data)), historical_data, 1)
            forecast_values = []
            for i in range(len(forecast_years)):
                pred = trend[0] * (len(historical_data) + i) + trend[1]
                forecast_values.append(float(pred * (1 + np.random.randn() * 0.02)))
            
            return {
                'type': 'line',
                'x': all_years,
                'series': [
                    {
                        'name': 'Historical',
                        'data': historical_data + [None] * len(forecast_years)
                    },
                    {
                        'name': 'Forecast',
                        'data': [None] * len(historical_years) + forecast_values
                    }
                ],
                'title': f'Forecast: {category} Spending ({income_group_clean})'
            }
        
        else:
            # Default: simple data
            return {
                'type': 'line',
                'x': years,
                'series': [{
                    'name': f'{income_group_clean} {category} spending',
                    'data': [float(base * multiplier * (1 + np.random.randn() * 0.1)) for _ in years]
                }],
                'title': f'{category.capitalize()} Spending Overview'
            }
    
    def _generate_analysis(self, income_group: str, category: str, chart_data: Dict) -> Dict[str, Any]:
        """Generate analysis based on query"""
        income_clean = self.income_mapping.get(income_group, 'Lowest_20%')
        
        # Sample analysis (in production, this would use the ML model)
        elasticity = 0.82 if 'low' in income_group else (0.45 if 'middle' in income_group else 0.25)
        lag_months = 3 if 'low' in income_group else 2
        
        return {
            'elasticity': elasticity,
            'lag_months': lag_months,
            'category': category,
            'income_group': income_clean,
            'interpretation': f'A 10% increase in oil prices leads to a {elasticity*10:.1f}% change in {category} spending for {income_clean} households'
        }
    
    def _generate_insights(self, income_group: str, category: str, analysis: Dict) -> List[str]:
        """Generate insights from analysis"""
        income_clean = self.income_mapping.get(income_group, 'Lowest_20%')
        
        insights = [
            f"{income_clean} households are {analysis['elasticity']/0.45:.1f}x more sensitive to oil price changes",
            f"Oil price changes affect {category} spending with a {analysis['lag_months']}-month lag",
            f"Recent trends show {category} spending is {('increasing' if np.random.random() > 0.5 else 'decreasing')}"
        ]
        
        if 'low' in income_group:
            insights.append("Low-income households spend a higher proportion of income on essential categories")
        
        return insights

# Global instance
query_processor = QueryProcessor()