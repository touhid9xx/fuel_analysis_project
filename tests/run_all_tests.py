# tests/run_all_tests.py
"""
Run all test suites together
python tests/run_all_tests.py
"""

import subprocess
import sys
from pathlib import Path
import time
import requests

def check_api_health():
    """Check if API is running"""
    try:
        response = requests.get("http://localhost:5000/api/health", timeout=2)
        return response.status_code == 200
    except:
        return False

def run_tests():
    """Run all test suites"""
    
    print("\n" + "="*80)
    print("RUNNING ALL TEST SUITES")
    print("="*80)
    
    # Check if API is running
    print("\nChecking API status...")
    if not check_api_health():
        print("API is not running!")
        print("\nPlease start the API first:")
        print("  cd api")
        print("  python app.py")
        print("\nOr from project root:")
        print("  python run_api.py")
        print("\nTest suite aborted.")
        return
    
    print("API is running on http://localhost:5000")
    
    test_files = [
        "test_api.py",
        "test_natural_language.py",
        "test_model_capabilities.py"
    ]
    
    results = {}
    
    for test_file in test_files:
        print(f"\nRunning: {test_file}")
        print("-" * 80)
        
        test_path = Path(__file__).parent / test_file
        
        if not test_path.exists():
            print(f"Test file not found: {test_file}")
            results[test_file] = {'error': 'File not found'}
            continue
        
        try:
            # Run with environment variable to handle encoding
            env = dict(**os.environ)
            env['PYTHONIOENCODING'] = 'utf-8'
            
            result = subprocess.run(
                [sys.executable, str(test_path)],
                capture_output=True,
                text=True,
                cwd=Path(__file__).parent,
                timeout=300,
                env=env
            )
            
            results[test_file] = {
                'returncode': result.returncode,
                'stdout': result.stdout,
                'stderr': result.stderr
            }
            
            # Print output
            if result.stdout:
                # Filter out encoding errors
                try:
                    print(result.stdout)
                except:
                    print("(Output contains non-printable characters)")
            if result.stderr:
                print("Errors:", result.stderr)
            
            if result.returncode == 0:
                print(f"PASSED: {test_file}")
            else:
                print(f"FAILED: {test_file} (return code: {result.returncode})")
                
        except subprocess.TimeoutExpired:
            print(f"TIMEOUT: {test_file}")
            results[test_file] = {'error': 'Timeout'}
        except Exception as e:
            print(f"ERROR running {test_file}: {str(e)}")
            results[test_file] = {'error': str(e)}
    
    # Print final summary
    print("\n" + "="*80)
    print("FINAL TEST SUMMARY")
    print("="*80)
    
    all_passed = True
    for test_file, result in results.items():
        if 'error' in result:
            status = "ERROR"
            all_passed = False
        elif result.get('returncode', 1) == 0:
            status = "PASSED"
        else:
            status = "FAILED"
            all_passed = False
        print(f"{status}: {test_file}")
    
    print("="*80)
    
    if all_passed:
        print("\nALL TESTS PASSED!")
        print("The API is fully functional and answers all research questions.")
        print("\nYou can now:")
        print("  - Visit http://localhost:5000 for API info")
        print("  - Test with your Next.js frontend at http://localhost:3000")
        print("  - Use Postman/curl to test endpoints")
    else:
        print("\nSome tests failed. Please review the output above.")
        print("\nCommon issues:")
        print("  - Make sure the API is running")
        print("  - Check that models are loaded properly")
        print("  - Verify all endpoints are accessible")

if __name__ == '__main__':
    import os
    run_tests()