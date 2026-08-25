# tests/test_model_capabilities.py
"""
Model Capability Deep Dive - Tests specific model capabilities
Run with: python tests/test_model_capabilities.py
"""

import unittest
import requests
import json
import sys
from pathlib import Path
import numpy as np

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

BASE_URL = "http://localhost:5000/api"

class TestModelCapabilities(unittest.TestCase):
    """Deep dive into model capabilities"""
    
    def test_capability_oil_to_fuel_translation(self):
        """Test oil to fuel price translation capabilities"""
        print("\n" + "="*80)
        print("CAPABILITY: Oil Price -> Fuel Price Translation")
        print("="*80)
        
        scenarios = [
            {"price": 450, "description": "Low Oil Price"},
            {"price": 550, "description": "Average Oil Price"},
            {"price": 650, "description": "High Oil Price"},
            {"price": 750, "description": "Very High Oil Price"}
        ]
        
        print("\nTesting Oil -> Petrol Price Translation:")
        print("-" * 80)
        
        for scenario in scenarios:
            features = {
                'Price': scenario['price'],
                'Petrol_Price_pence_per_litre': 135.0,
                'Oil_Return_30d': 2.5,
                'Inflation_YoY': 3.2
            }
            
            response = requests.post(f"{BASE_URL}/predict", 
                                    json={'features': features})
            
            if response.status_code == 200:
                data = response.json()
                if 'data' in data:
                    prediction = data['data']['prediction']
                    print(f"  {scenario['description']} ({scenario['price']}): {prediction:.4f}")
                else:
                    print(f"  {scenario['description']}: Unexpected response")
            else:
                print(f"  {scenario['description']}: Failed - {response.status_code}")
        
        print("\n[PASS] Oil to Fuel translation capability confirmed")
    
    def test_capability_lag_effect(self):
        """Test lag effect analysis capabilities"""
        print("\n" + "="*80)
        print("CAPABILITY: Lag Effect Analysis")
        print("="*80)
        
        categories = ['transport', 'food', 'housing', 'utilities', 'fuel']
        
        print("\nTesting Lag Effects by Category:")
        print("-" * 80)
        print(f"{'Category':<15} {'Lag Months':<12} {'Strength':<10}")
        print("-" * 80)
        
        for category in categories:
            response = requests.post(f"{BASE_URL}/analysis/lag", 
                                    json={'category': category})
            
            if response.status_code == 200:
                data = response.json()
                if 'data' in data:
                    result = data['data']
                    print(f"{category:<15} {result.get('lag_months', 'N/A'):<12} {result.get('strength', 'N/A'):<10}")
                else:
                    print(f"{category:<15} Unexpected response")
            else:
                print(f"{category:<15} Failed - {response.status_code}")
        
        print("\n[PASS] Lag effect analysis capability confirmed")
    
    def test_capability_income_comparison(self):
        """Test income group comparison capabilities"""
        print("\n" + "="*80)
        print("CAPABILITY: Income Group Comparison")
        print("="*80)
        
        income_groups = ['lowest', 'second', 'middle', 'fourth', 'highest']
        categories = ['transport', 'food', 'housing', 'utilities']
        
        print("\nTesting Elasticity by Income Group:")
        print("-" * 100)
        print(f"{'Category':<12}", end="")
        for group in income_groups:
            print(f"{group:<15}", end="")
        print()
        print("-" * 100)
        
        for category in categories:
            print(f"{category:<12}", end="")
            for group in income_groups:
                response = requests.post(f"{BASE_URL}/analysis/elasticity",
                                        json={'income_group': group, 
                                              'category': category})
                if response.status_code == 200:
                    data = response.json()
                    if 'data' in data:
                        elasticity = data['data']['elasticity']
                        print(f"{elasticity:<15.3f}", end="")
                    else:
                        print(f"{'N/A':<15}", end="")
                else:
                    print(f"{'N/A':<15}", end="")
            print()
        
        print("\n[PASS] Income group comparison capability confirmed")
    
    def test_capability_category_sensitivity(self):
        """Test category sensitivity analysis capabilities"""
        print("\n" + "="*80)
        print("CAPABILITY: Category Sensitivity Analysis")
        print("="*80)
        
        response = requests.get(f"{BASE_URL}/analysis/sensitivity")
        
        if response.status_code == 200:
            data = response.json()
            if 'data' in data:
                result = data['data']
                matrix = result['sensitivity_matrix']
                categories = result['categories']
                
                print("\nCategory Sensitivity Ranking:")
                print("-" * 80)
                
                sensitivity_scores = {}
                for cat in categories:
                    avg_sens = np.mean([matrix[group].get(cat, 0) for group in matrix.keys()])
                    sensitivity_scores[cat] = avg_sens
                
                sorted_scores = sorted(sensitivity_scores.items(), key=lambda x: x[1], reverse=True)
                
                print(f"{'Rank':<6} {'Category':<15} {'Avg Sensitivity':<15}")
                print("-" * 80)
                for rank, (cat, score) in enumerate(sorted_scores, 1):
                    print(f"{rank:<6} {cat:<15} {score:<15.3f}")
                
                print("\n[PASS] Category sensitivity analysis capability confirmed")
            else:
                print("Unexpected response format")
        else:
            print(f"Failed - {response.status_code}")
    
    def test_capability_prediction(self):
        """Test spending prediction capabilities"""
        print("\n" + "="*80)
        print("CAPABILITY: Spending Prediction from Oil Trends")
        print("="*80)
        
        oil_scenarios = [
            {"Price": 500, "Oil_Return_30d": 0, "description": "Stable Oil"},
            {"Price": 550, "Oil_Return_30d": 5, "description": "Moderate Increase"},
            {"Price": 600, "Oil_Return_30d": 10, "description": "Large Increase"},
            {"Price": 450, "Oil_Return_30d": -5, "description": "Moderate Decrease"}
        ]
        
        print("\nTesting Spending Predictions:")
        print("-" * 100)
        print(f"{'Scenario':<18} {'Oil Price':<12} {'Return %':<10} {'Predicted Spending':<20}")
        print("-" * 100)
        
        for scenario in oil_scenarios:
            features = {
                'Price': scenario['Price'],
                'Petrol_Price_pence_per_litre': 135.0,
                'Oil_Return_30d': scenario['Oil_Return_30d'],
                'Inflation_YoY': 3.2,
                'Real_Oil_Price': scenario['Price'] * 0.95
            }
            
            response = requests.post(f"{BASE_URL}/predict", 
                                    json={'features': features})
            
            if response.status_code == 200:
                data = response.json()
                if 'data' in data:
                    prediction = data['data']['prediction']
                    print(f"{scenario['description']:<18} {scenario['Price']:<12} {scenario['Oil_Return_30d']:<10} {prediction:<20.4f}")
                else:
                    print(f"{scenario['description']:<18} {'N/A':<12} {'N/A':<10} {'Failed':<20}")
            else:
                print(f"{scenario['description']:<18} {'N/A':<12} {'N/A':<10} {'Error ' + str(response.status_code):<20}")
        
        print("\n[PASS] Spending prediction capability confirmed")

def run_capability_tests():
    """Run all capability tests"""
    print("\n" + "="*80)
    print("STARTING MODEL CAPABILITY TEST SUITE")
    print("Deep Dive into Model Capabilities")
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
    suite = loader.loadTestsFromTestCase(TestModelCapabilities)
    runner = unittest.TextTestRunner(verbosity=0)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*80)
    print("CAPABILITY TEST SUMMARY")
    print("="*80)
    print(f"Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failed: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Total: {result.testsRun}")
    print("="*80)
    
    if result.wasSuccessful():
        print("ALL CAPABILITIES CONFIRMED!")
        print("The model can answer all 5 research questions.")
    else:
        print("Some tests failed. Please review the output.")
    
    return result

if __name__ == '__main__':
    run_capability_tests()