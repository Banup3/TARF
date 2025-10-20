"""
Quick API test script to verify web_api.py is working
"""
import requests
import json

BASE_URL = "http://localhost:5000"

def test_endpoint(name, method, endpoint, data=None):
    """Test a single endpoint"""
    try:
        url = f"{BASE_URL}{endpoint}"
        print(f"\n{'='*60}")
        print(f"Testing: {name}")
        print(f"URL: {url}")
        
        if method == "GET":
            response = requests.get(url, timeout=10)
        else:
            response = requests.post(url, json=data, timeout=10)
        
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    print("eCourts API Test Suite")
    print("="*60)
    
    results = {}
    
    # Test 1: Health Check
    results['health'] = test_endpoint(
        "Health Check",
        "GET",
        "/api/health"
    )
    
    # Test 2: Home Page
    results['home'] = test_endpoint(
        "Home Page",
        "GET",
        "/"
    )
    
    # Test 3: States List (may fail due to eCourts API issues)
    results['states'] = test_endpoint(
        "States List",
        "GET",
        "/api/states"
    )
    
    # Test 4: Search by CNR (example CNR, may not exist)
    results['search'] = test_endpoint(
        "Search by CNR",
        "GET",
        "/api/search/MHAU019999992015"
    )
    
    # Summary
    print(f"\n{'='*60}")
    print("Test Results Summary:")
    print("="*60)
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name:20} {status}")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    print(f"\nPassed: {passed}/{total}")

if __name__ == "__main__":
    main()
