# tests/test_api.py
"""
Comprehensive API Test Suite
Run with: python tests/test_api.py
"""

import unittest
import json
import requests
import sys
from pathlib import Path
from datetime import datetime

# API Base URL
BASE_URL = "http://localhost:5000/api"

class TestOilPriceAPI(unittest.TestCase):
    """Test suite for Oil Price Impact API"""
    
    @classmethod
    def setUpClass(cls):
        """Setup test environment"""
        print("\n" + "="*80)
        print("OIL PRICE IMPACT API - COMPREHENSIVE TEST SUITE")
        print("="*80)
        print(f"Test Run: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Base URL: {BASE_URL}")
        
        # Test data
        cls.test_features = {
            'Price': 550.0,
            'Petrol_Price_pence_per_litre': 135.0,
            'Diesel_Price_pence_per_litre': 142.0,
            'Oil_Return_30d': 2.5,
            'Inflation_YoY': 3.2,
            'Real_Oil_Price': 520.0,
            'Total_Spending_Lowest_20%': 45.6,
            'Total_Spending_Middle_20%': 78.2,
            'Total_Spending_Highest_20%': 125.4
        }
        
        cls.test_query = "Show me how oil price changes affect low-income transport spending"
    
    def test_01_health_check(self):
        """Test health check endpoint"""
        print("\nTesting: Health Check")
        response = requests.get(f"{BASE_URL}/health")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['data']['status'], 'healthy')
        print(f"  Status: {data['data']['status']}")
        print(f"  Service: {data['data']['service']}")
        print(f"  Version: {data['data']['version']}")
    
    def test_02_readiness_check(self):
        """Test readiness check endpoint"""
        print("\nTesting: Readiness Check")
        response = requests.get(f"{BASE_URL}/ready")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertTrue(data['success'])
        self.assertTrue(data['data']['ready'])
        print(f"  Ready: {data['data']['ready']}")
        print(f"  Models Loaded: {data['data']['models_loaded']}")
        print(f"  Model Count: {data['data']['model_count']}")
    
    def test_03_list_models(self):
        """Test list models endpoint"""
        print("\nTesting: List Models")
        response = requests.get(f"{BASE_URL}/models")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertTrue(data['success'])
        self.assertIn('data', data)
        
        model_info = data['data']
        print(f"  Total Models: {model_info['total_models']}")
        print(f"  Features: {model_info['feature_count']}")
        print(f"  Targets: {model_info['target_count']}")
        print(f"  Scaler Loaded: {model_info['scaler_loaded']}")
        print(f"  Imputer Loaded: {model_info['imputer_loaded']}")
        
        # Print all model names
        print(f"\n  Available Models ({len(model_info['model_names'])}):")
        for i, model in enumerate(model_info['model_names'][:10], 1):
            print(f"    {i}. {model}")
        if len(model_info['model_names']) > 10:
            print(f"    ... and {len(model_info['model_names'])-10} more")
    
    def test_04_predict(self):
        """Test prediction endpoint"""
        print("\nTesting: Prediction")
        
        payload = {
            'features': self.test_features,
            'model': 'best'
        }
        
        response = requests.post(f"{BASE_URL}/predict", json=payload)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertTrue(data['success'])
        self.assertIn('prediction', data['data'])
        
        print(f"  Prediction: {data['data']['prediction']:.4f}")
        print(f"  Model Used: {data['data']['model_used']}")
        print(f"  Feature Count: {data['data']['feature_count']}")
    
    def test_05_predict_multi(self):
        """Test multi-target prediction endpoint"""
        print("\nTesting: Multi-Target Prediction")
        
        payload = {
            'features': self.test_features
        }
        
        response = requests.post(f"{BASE_URL}/predict/multi", json=payload)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertTrue(data['success'])
        
        predictions = data['data']
        print(f"  Total Predictions: {len(predictions)}")
        
        # Print first 5 predictions
        print("\n  Sample Predictions:")
        for i, (model, value) in enumerate(list(predictions.items())[:5], 1):
            if value is not None:
                print(f"    {i}. {model}: {value:.4f}")
            else:
                print(f"    {i}. {model}: Failed")
    
    def test_06_query_validation(self):
        """Test query validation endpoint"""
        print("\nTesting: Query Validation")
        
        payload = {
            'query': self.test_query
        }
        
        response = requests.post(f"{BASE_URL}/query/validate", json=payload)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertTrue(data['success'])
        
        validation = data['data']
        print(f"  Valid: {validation['valid']}")
        print(f"  Original: {validation['parsed']['original'][:50]}...")
        
        if validation['valid']:
            components = validation['parsed']['components']
            print(f"\n  Parsed Components:")
            for key, value in components.items():
                print(f"    - {key}: {value}")
    
    def test_07_query_processing(self):
        """Test query processing endpoint"""
        print("\nTesting: Query Processing")
        
        payload = {
            'query': self.test_query
        }
        
        response = requests.post(f"{BASE_URL}/query", json=payload)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertTrue(data['success'])
        
        result = data['data']
        print(f"  Query Processed Successfully")
        
        # Check chart data
        chart_data = result['chart_data']
        print(f"\n  Chart Data:")
        print(f"    - Type: {chart_data.get('type', 'Unknown')}")
        if 'x' in chart_data:
            print(f"    - X Values: {len(chart_data['x'])} points")
        if 'series' in chart_data:
            print(f"    - Series: {len(chart_data['series'])}")
            for series in chart_data['series']:
                print(f"      * {series.get('name', 'Unnamed')}: {len(series.get('data', []))} points")
        
        # Check analysis
        analysis = result['analysis']
        print(f"\n  Analysis:")
        print(f"    - Elasticity: {analysis.get('elasticity', 'N/A')}")
        print(f"    - Lag Months: {analysis.get('lag_months', 'N/A')}")
        print(f"    - Category: {analysis.get('category', 'N/A')}")
        print(f"    - Interpretation: {analysis.get('interpretation', 'N/A')}")
        
        # Check insights
        insights = result['insights']
        print(f"\n  Insights:")
        for i, insight in enumerate(insights, 1):
            print(f"    {i}. {insight}")
    
    def test_08_example_queries(self):
        """Test example queries endpoint"""
        print("\nTesting: Example Queries")
        
        response = requests.get(f"{BASE_URL}/query/examples")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertTrue(data['success'])
        
        examples = data['data']['examples']
        print(f"  Examples: {len(examples)}")
        
        for i, example in enumerate(examples[:5], 1):
            print(f"    {i}. {example}")
        if len(examples) > 5:
            print(f"    ... and {len(examples)-5} more")
    
    def test_09_elasticity(self):
        """Test elasticity endpoint"""
        print("\nTesting: Elasticity Calculation")
        
        payload = {
            'income_group': 'lowest',
            'category': 'transport'
        }
        
        response = requests.post(f"{BASE_URL}/analysis/elasticity", json=payload)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertTrue(data['success'])
        
        result = data['data']
        print(f"  Income Group: {result['income_group']}")
        print(f"  Category: {result['category']}")
        print(f"  Elasticity: {result['elasticity']:.3f}")
        print(f"  Interpretation: {result['interpretation']}")
    
    def test_10_lag_effect(self):
        """Test lag effect endpoint"""
        print("\nTesting: Lag Effect")
        
        payload = {
            'category': 'transport'
        }
        
        response = requests.post(f"{BASE_URL}/analysis/lag", json=payload)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertTrue(data['success'])
        
        result = data['data']
        print(f"  Category: {result['category']}")
        print(f"  Lag Months: {result['lag_months']}")
        print(f"  Strength: {result['strength']:.2f}")
        print(f"  Interpretation: {result['interpretation']}")
    
    def test_11_sensitivity_summary(self):
        """Test sensitivity summary endpoint"""
        print("\nTesting: Sensitivity Summary")
        
        response = requests.get(f"{BASE_URL}/analysis/sensitivity")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertTrue(data['success'])
        
        result = data['data']
        matrix = result['sensitivity_matrix']
        
        print(f"  Categories: {len(result['categories'])}")
        print(f"  Income Groups: {len(result['income_groups'])}")
        
        print("\n  Sensitivity Matrix:")
        print("  " + "-"*60)
        print(f"  {'Income Group':<15}", end="")
        for cat in result['categories'][:3]:
            print(f"{cat:<15}", end="")
        print()
        print("  " + "-"*60)
        for group in result['income_groups']:
            print(f"  {group:<15}", end="")
            for cat in result['categories'][:3]:
                print(f"{matrix[group][cat]:<15.2f}", end="")
            print()
        print("  " + "-"*60)

def run_tests():
    """Run all tests with detailed output"""
    print("\n" + "="*80)
    print("STARTING API TEST SUITE")
    print("="*80)
    
    # Check if API is running
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=2)
        print(f"API is running (Status: {response.status_code})")
    except requests.exceptions.ConnectionError:
        print("API is not running! Please start the API first:")
        print("  cd api && python app.py")
        print("\nTest suite aborted.")
        return
    
    # Run tests
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestOilPriceAPI)
    runner = unittest.TextTestRunner(verbosity=0)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failed: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Total: {result.testsRun}")
    print("="*80)
    
    if result.wasSuccessful():
        print("ALL TESTS PASSED! API is ready.")
    else:
        print("Some tests failed. Please check the output above.")
    
    return result

if __name__ == '__main__':
    run_tests()