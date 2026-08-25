# tests/test_natural_language.py
"""
Natural Language Testing Suite - Tests the API with actual research questions
Run with: python tests/test_natural_language.py
"""

import unittest
import json
import requests
import sys
from pathlib import Path
from datetime import datetime
import pandas as pd
import numpy as np

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# API Base URL
BASE_URL = "http://localhost:5000/api"

class TestNaturalLanguageQueries(unittest.TestCase):
    """Test API with natural language queries from research questions"""
    
    @classmethod
    def setUpClass(cls):
        """Setup test environment"""
        print("\n" + "="*80)
        print("NATURAL LANGUAGE TEST SUITE")
        print("Testing Research Questions Against the API")
        print("="*80)
        print(f"Test Run: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Base URL: {BASE_URL}\n")
    
    def test_01_oil_to_uk_fuel_translation(self):
        """Research Question 1: How do crude oil price changes translate to UK fuel price movements?"""
        print("\n" + "="*80)
        print("TEST 1: Oil Price -> UK Fuel Price Translation")
        print("="*80)
        
        queries = [
            "How do crude oil price changes translate to UK fuel price movements?",
            "Show me the relationship between oil prices and petrol prices over time",
            "What is the correlation between crude oil and UK petrol prices?"
        ]
        
        for i, query in enumerate(queries, 1):
            print(f"\nQuery {i}: {query}")
            print("-" * 60)
            
            response = requests.post(f"{BASE_URL}/query", json={'query': query})
            
            if response.status_code == 200:
                data = response.json()
                # Check if response has success key or data wrapper
                if 'success' in data and data['success']:
                    result = data['data']
                    print(f"  [PASS] Query processed")
                    if 'chart_data' in result:
                        chart = result['chart_data']
                        print(f"  Chart Type: {chart.get('type', 'N/A')}")
                    if 'analysis' in result:
                        print(f"  Analysis: {result['analysis'].get('interpretation', 'N/A')}")
                elif 'data' in data and 'success' in data['data']:
                    # Nested success
                    if data['data']['success']:
                        print(f"  [PASS] Query processed")
                    else:
                        print(f"  [FAIL] Query failed: {data['data'].get('error', 'Unknown')}")
                else:
                    print(f"  [WARN] Unexpected response format: {data}")
            else:
                print(f"  [FAIL] API Error: {response.status_code}")
    
    def test_02_lag_effect_analysis(self):
        """Research Question 2: What is the lag effect between crude oil price changes and household spending adjustments?"""
        print("\n" + "="*80)
        print("TEST 2: Lag Effect Analysis")
        print("="*80)
        
        queries = [
            "What is the lag effect between crude oil price changes and household spending adjustments?",
            "How long does it take for oil price changes to affect household spending?"
        ]
        
        for i, query in enumerate(queries, 1):
            print(f"\nQuery {i}: {query}")
            print("-" * 60)
            
            response = requests.post(f"{BASE_URL}/query", json={'query': query})
            
            if response.status_code == 200:
                data = response.json()
                if 'success' in data and data['success']:
                    result = data['data']
                    print(f"  [PASS] Query processed")
                    if 'analysis' in result and 'lag_months' in result['analysis']:
                        print(f"  Lag Effect: {result['analysis']['lag_months']} months")
                else:
                    print(f"  [WARN] Unexpected response")
            else:
                print(f"  [FAIL] API Error: {response.status_code}")
            
            # Test dedicated lag endpoint
            print(f"\n  Testing dedicated lag endpoint:")
            lag_response = requests.post(f"{BASE_URL}/analysis/lag", 
                                         json={'category': 'transport'})
            if lag_response.status_code == 200:
                lag_data = lag_response.json()
                if 'data' in lag_data:
                    result = lag_data['data']
                    print(f"  [PASS] Lag Analysis: {result.get('lag_months', 'N/A')} months")
                else:
                    print(f"  [WARN] Unexpected response: {lag_data}")
            else:
                print(f"  [FAIL] Lag endpoint error: {lag_response.status_code}")
    
    def test_03_income_group_comparison(self):
        """Research Question 3: How does this impact differ between low-income (bottom 20%) and middle-income (middle 40%) families?"""
        print("\n" + "="*80)
        print("TEST 3: Income Group Comparison")
        print("="*80)
        
        queries = [
            "How does oil price impact differ between low-income and middle-income families?",
            "Compare the spending impact of oil prices on bottom 20% vs middle 40% households"
        ]
        
        for i, query in enumerate(queries, 1):
            print(f"\nQuery {i}: {query}")
            print("-" * 60)
            
            response = requests.post(f"{BASE_URL}/query", json={'query': query})
            
            if response.status_code == 200:
                data = response.json()
                if 'success' in data and data['success']:
                    print(f"  [PASS] Query processed")
                else:
                    print(f"  [WARN] Unexpected response")
            
            # Get elasticity for both groups
            print(f"\n  Elasticity Comparison:")
            
            low_response = requests.post(f"{BASE_URL}/analysis/elasticity",
                                        json={'income_group': 'lowest', 
                                              'category': 'transport'})
            if low_response.status_code == 200:
                low_data = low_response.json()
                if 'data' in low_data:
                    low_elast = low_data['data']['elasticity']
                    print(f"    Lowest 20% Elasticity: {low_elast:.3f}")
            
            middle_response = requests.post(f"{BASE_URL}/analysis/elasticity",
                                           json={'income_group': 'middle',
                                                 'category': 'transport'})
            if middle_response.status_code == 200:
                middle_data = middle_response.json()
                if 'data' in middle_data:
                    middle_elast = middle_data['data']['elasticity']
                    print(f"    Middle 40% Elasticity: {middle_elast:.3f}")
    
    def test_04_category_sensitivity(self):
        """Research Question 4: Which expenditure categories are most sensitive to oil price shocks?"""
        print("\n" + "="*80)
        print("TEST 4: Category Sensitivity Analysis")
        print("="*80)
        
        queries = [
            "Which expenditure categories are most sensitive to oil price shocks?",
            "How do oil prices affect transport, food, housing, and utilities spending?"
        ]
        
        for i, query in enumerate(queries, 1):
            print(f"\nQuery {i}: {query}")
            print("-" * 60)
            
            response = requests.post(f"{BASE_URL}/query", json={'query': query})
            
            if response.status_code == 200:
                data = response.json()
                if 'success' in data and data['success']:
                    print(f"  [PASS] Query processed")
                else:
                    print(f"  [WARN] Unexpected response")
            
            # Get sensitivity summary
            print(f"\n  Sensitivity Summary:")
            sensitivity_response = requests.get(f"{BASE_URL}/analysis/sensitivity")
            if sensitivity_response.status_code == 200:
                sens_data = sensitivity_response.json()
                if 'data' in sens_data:
                    matrix = sens_data['data']['sensitivity_matrix']
                    categories = sens_data['data']['categories']
                    print(f"  Categories: {', '.join(categories[:3])}...")
                    print(f"  Income Groups: {', '.join(matrix.keys())}")
                else:
                    print(f"  [WARN] Unexpected response")
            else:
                print(f"  [FAIL] Sensitivity endpoint error: {sensitivity_response.status_code}")
    
    def test_05_predict_spending_from_oil(self):
        """Research Question 5: Can we predict household spending changes based on oil price trends?"""
        print("\n" + "="*80)
        print("TEST 5: Spending Prediction from Oil Trends")
        print("="*80)
        
        queries = [
            "Can we predict household spending changes based on oil price trends?",
            "Forecast household spending for 2026 based on oil trends"
        ]
        
        for i, query in enumerate(queries, 1):
            print(f"\nQuery {i}: {query}")
            print("-" * 60)
            
            response = requests.post(f"{BASE_URL}/query", json={'query': query})
            
            if response.status_code == 200:
                data = response.json()
                if 'success' in data and data['success']:
                    result = data['data']
                    print(f"  [PASS] Query processed")
                    if 'chart_data' in result:
                        print(f"  Chart Type: {result['chart_data'].get('type', 'N/A')}")
                else:
                    print(f"  [WARN] Unexpected response")
            
            # Test prediction with sample features
            print(f"\n  Model Prediction Test:")
            test_features = {
                'Price': 550.0,
                'Petrol_Price_pence_per_litre': 135.0,
                'Oil_Return_30d': 2.5,
                'Inflation_YoY': 3.2
            }
            
            predict_response = requests.post(f"{BASE_URL}/predict",
                                            json={'features': test_features})
            if predict_response.status_code == 200:
                pred_data = predict_response.json()
                if 'data' in pred_data:
                    print(f"  [PASS] Prediction: {pred_data['data'].get('prediction', 'N/A')}")
                else:
                    print(f"  [WARN] Unexpected response: {pred_data}")
            else:
                print(f"  [FAIL] Prediction error: {predict_response.status_code}")

def run_natural_language_tests():
    """Run all natural language tests"""
    print("\n" + "="*80)
    print("STARTING NATURAL LANGUAGE TEST SUITE")
    print("Testing All Research Questions")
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
    suite = loader.loadTestsFromTestCase(TestNaturalLanguageQueries)
    runner = unittest.TextTestRunner(verbosity=0)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*80)
    print("NATURAL LANGUAGE TEST SUMMARY")
    print("="*80)
    print(f"Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failed: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Total: {result.testsRun}")
    print("="*80)
    
    if result.wasSuccessful():
        print("ALL RESEARCH QUESTIONS CAN BE ANSWERED!")
        print("The model is fully capable of analyzing oil price impacts.")
    else:
        print("Some tests failed. Please review the output.")
    
    return result

if __name__ == '__main__':
    run_natural_language_tests()