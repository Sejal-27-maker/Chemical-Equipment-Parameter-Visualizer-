"""
API Integration Test Script
Tests the running Django server with actual HTTP requests.
"""
import requests
import os
import json

BASE_URL = "http://localhost:8000/api"
TEST_USER = {
    "username": "integration_test_user",
    "email": "integration@test.com", 
    "password": "testpassword123"
}

def print_result(test_name, passed, message=""):
    status = "[PASS]" if passed else "[FAIL]"
    print(f"{status} {test_name}")
    if message and not passed:
        print(f"       Error: {message}")

def run_integration_tests():
    print("="*60)
    print("INTEGRATION TESTS - Chemical Equipment Parameter Visualizer")
    print("="*60)
    print(f"Testing against: {BASE_URL}")
    print("-"*60)
    
    passed = 0
    failed = 0
    token = None
    session_id = None
    
    # Test 1: Register new user
    try:
        resp = requests.post(f"{BASE_URL}/auth/register/", json=TEST_USER)
        if resp.status_code == 201:
            token = resp.json().get('token')
            print_result("1. User Registration", True)
            passed += 1
        elif resp.status_code == 400 and 'username' in resp.json():
            # User already exists, try login
            print_result("1. User Registration", True, "User exists, will login")
            passed += 1
        else:
            print_result("1. User Registration", False, resp.text)
            failed += 1
    except Exception as e:
        print_result("1. User Registration", False, str(e))
        failed += 1
    
    # Test 2: Login
    try:
        resp = requests.post(f"{BASE_URL}/auth/login/", json={
            "username": TEST_USER["username"],
            "password": TEST_USER["password"]
        })
        if resp.status_code == 200:
            token = resp.json().get('token')
            print_result("2. User Login", True)
            passed += 1
        else:
            print_result("2. User Login", False, resp.text)
            failed += 1
    except Exception as e:
        print_result("2. User Login", False, str(e))
        failed += 1
    
    if not token:
        print("\nCannot continue without authentication token!")
        return passed, failed
    
    headers = {"Authorization": f"Token {token}"}
    
    # Test 3: Get Current User
    try:
        resp = requests.get(f"{BASE_URL}/auth/user/", headers=headers)
        if resp.status_code == 200 and resp.json().get('username') == TEST_USER["username"]:
            print_result("3. Get Current User", True)
            passed += 1
        else:
            print_result("3. Get Current User", False, resp.text)
            failed += 1
    except Exception as e:
        print_result("3. Get Current User", False, str(e))
        failed += 1
    
    # Test 4: Upload CSV file
    try:
        sample_csv_path = os.path.join(os.path.dirname(__file__), '..', 'sample_equipment_data.csv')
        if os.path.exists(sample_csv_path):
            with open(sample_csv_path, 'rb') as f:
                resp = requests.post(f"{BASE_URL}/upload/", files={"file": f}, headers=headers)
            if resp.status_code == 201:
                session_id = resp.json().get('session', {}).get('id')
                record_count = resp.json().get('session', {}).get('total_count')
                print_result(f"4. Upload CSV File ({record_count} records)", True)
                passed += 1
            else:
                print_result("4. Upload CSV File", False, resp.text)
                failed += 1
        else:
            print_result("4. Upload CSV File", False, "Sample CSV not found")
            failed += 1
    except Exception as e:
        print_result("4. Upload CSV File", False, str(e))
        failed += 1
    
    # Test 5: Get History
    try:
        resp = requests.get(f"{BASE_URL}/history/", headers=headers)
        if resp.status_code == 200 and isinstance(resp.json(), list):
            print_result(f"5. Get History ({len(resp.json())} sessions)", True)
            passed += 1
            if not session_id and len(resp.json()) > 0:
                session_id = resp.json()[0].get('id')
        else:
            print_result("5. Get History", False, resp.text)
            failed += 1
    except Exception as e:
        print_result("5. Get History", False, str(e))
        failed += 1
    
    if not session_id:
        print("\nNo session available for further tests!")
        return passed, failed
    
    # Test 6: Get Session Detail
    try:
        resp = requests.get(f"{BASE_URL}/session/{session_id}/", headers=headers)
        if resp.status_code == 200 and 'equipment_data' in resp.json():
            eq_count = len(resp.json().get('equipment_data', []))
            print_result(f"6. Get Session Detail (id={session_id}, {eq_count} equipment)", True)
            passed += 1
        else:
            print_result("6. Get Session Detail", False, resp.text)
            failed += 1
    except Exception as e:
        print_result("6. Get Session Detail", False, str(e))
        failed += 1
    
    # Test 7: Get Summary
    try:
        resp = requests.get(f"{BASE_URL}/summary/{session_id}/", headers=headers)
        if resp.status_code == 200 and 'type_distribution' in resp.json():
            summary = resp.json()
            print_result(f"7. Get Summary (avg flow={summary.get('avg_flowrate'):.1f})", True)
            passed += 1
        else:
            print_result("7. Get Summary", False, resp.text)
            failed += 1
    except Exception as e:
        print_result("7. Get Summary", False, str(e))
        failed += 1
    
    # Test 8: Generate PDF Report
    try:
        resp = requests.get(f"{BASE_URL}/report/{session_id}/", headers=headers)
        if resp.status_code == 200 and resp.headers.get('Content-Type') == 'application/pdf':
            pdf_size = len(resp.content)
            print_result(f"8. Generate PDF Report ({pdf_size} bytes)", True)
            passed += 1
        else:
            print_result("8. Generate PDF Report", False, f"Status: {resp.status_code}")
            failed += 1
    except Exception as e:
        print_result("8. Generate PDF Report", False, str(e))
        failed += 1
    
    # Test 9: Unauthorized Access
    try:
        resp = requests.get(f"{BASE_URL}/history/")  # No auth header
        if resp.status_code == 401:
            print_result("9. Unauthorized Access Blocked", True)
            passed += 1
        else:
            print_result("9. Unauthorized Access Blocked", False, f"Got {resp.status_code}")
            failed += 1
    except Exception as e:
        print_result("9. Unauthorized Access Blocked", False, str(e))
        failed += 1
    
    # Test 10: 404 for Non-existent Session
    try:
        resp = requests.get(f"{BASE_URL}/session/99999/", headers=headers)
        if resp.status_code == 404:
            print_result("10. 404 for Non-existent Session", True)
            passed += 1
        else:
            print_result("10. 404 for Non-existent Session", False, f"Got {resp.status_code}")
            failed += 1
    except Exception as e:
        print_result("10. 404 for Non-existent Session", False, str(e))
        failed += 1
    
    return passed, failed

if __name__ == "__main__":
    try:
        passed, failed = run_integration_tests()
        
        print("-"*60)
        print(f"Results: {passed} passed, {failed} failed")
        print(f"Success Rate: {passed/(passed+failed)*100:.1f}%")
        print("="*60)
        
        if failed > 0:
            exit(1)
    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Cannot connect to server at http://localhost:8000")
        print("Make sure the Django server is running:")
        print("  cd backend && .\\venv\\Scripts\\python manage.py runserver")
        exit(1)
