#!/usr/bin/env python3
"""
SevaSetu Backend API Test Script
This script tests the main API endpoints to ensure they're working correctly.
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000/api"

def test_endpoint(method, endpoint, data=None, headers=None, expected_status=200):
    """Test an API endpoint"""
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method.upper() == 'GET':
            response = requests.get(url, headers=headers)
        elif method.upper() == 'POST':
            response = requests.post(url, json=data, headers=headers)
        elif method.upper() == 'PUT':
            response = requests.put(url, json=data, headers=headers)
        elif method.upper() == 'DELETE':
            response = requests.delete(url, headers=headers)
        
        print(f"{method.upper()} {endpoint}")
        print(f"Status: {response.status_code}")
        
        if response.status_code == expected_status:
            print("✓ PASS")
        else:
            print("✗ FAIL")
            print(f"Expected: {expected_status}, Got: {response.status_code}")
        
        try:
            response_data = response.json()
            print(f"Response: {json.dumps(response_data, indent=2)}")
        except:
            print(f"Response: {response.text}")
        
        print("-" * 50)
        return response
        
    except requests.exceptions.ConnectionError:
        print(f"✗ FAIL - Cannot connect to {url}")
        print("Make sure the backend server is running on localhost:5000")
        print("-" * 50)
        return None
    except Exception as e:
        print(f"✗ FAIL - Error: {str(e)}")
        print("-" * 50)
        return None

def main():
    """Run API tests"""
    print("=" * 60)
    print("SevaSetu Backend API Tests")
    print("=" * 60)
    
    # Test 1: Health check (if you add a health endpoint)
    print("1. Testing basic connectivity...")
    response = test_endpoint('GET', '/stats', expected_status=200)
    
    if not response:
        print("Cannot connect to backend. Please ensure:")
        print("1. Backend server is running (python run_backend.py)")
        print("2. Server is accessible on localhost:5000")
        return
    
    # Test 2: Register a volunteer
    print("2. Testing volunteer registration...")
    volunteer_data = {
        "email": f"test_volunteer_{int(time.time())}@example.com",
        "password": "testpass123",
        "user_type": "volunteer",
        "full_name": "Test Volunteer",
        "phone": "+1234567890",
        "skills": ["teaching", "healthcare"],
        "interests": ["education", "environment"]
    }
    
    register_response = test_endpoint('POST', '/register', data=volunteer_data, expected_status=201)
    
    # Test 3: Login with the registered volunteer
    print("3. Testing volunteer login...")
    login_data = {
        "email": volunteer_data["email"],
        "password": volunteer_data["password"]
    }
    
    login_response = test_endpoint('POST', '/login', data=login_data, expected_status=200)
    
    volunteer_token = None
    if login_response and login_response.status_code == 200:
        try:
            volunteer_token = login_response.json().get('token')
            print(f"✓ Got volunteer token: {volunteer_token[:20]}...")
        except:
            print("✗ Failed to get token from login response")
    
    # Test 4: Get volunteer profile
    if volunteer_token:
        print("4. Testing volunteer profile access...")
        headers = {"Authorization": f"Bearer {volunteer_token}"}
        test_endpoint('GET', '/profile', headers=headers, expected_status=200)
        
        print("5. Testing volunteer dashboard...")
        test_endpoint('GET', '/volunteer/dashboard', headers=headers, expected_status=200)
    
    # Test 5: Register an NGO
    print("6. Testing NGO registration...")
    ngo_data = {
        "email": f"test_ngo_{int(time.time())}@example.com",
        "password": "testpass123",
        "user_type": "ngo",
        "organization_name": "Test NGO",
        "contact_person": "NGO Manager",
        "phone": "+1234567890",
        "description": "A test NGO for API testing",
        "focus_areas": ["education", "healthcare"]
    }
    
    test_endpoint('POST', '/register', data=ngo_data, expected_status=201)
    
    # Test 6: Login with admin credentials
    print("7. Testing admin login...")
    admin_login_data = {
        "email": "admin@sevasetu.com",
        "password": "admin123"
    }
    
    admin_login_response = test_endpoint('POST', '/login', data=admin_login_data, expected_status=200)
    
    admin_token = None
    if admin_login_response and admin_login_response.status_code == 200:
        try:
            admin_token = admin_login_response.json().get('token')
            print(f"✓ Got admin token: {admin_token[:20]}...")
        except:
            print("✗ Failed to get admin token")
    
    # Test 7: Admin dashboard
    if admin_token:
        print("8. Testing admin dashboard...")
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        test_endpoint('GET', '/admin/dashboard', headers=admin_headers, expected_status=200)
        
        print("9. Testing pending NGO approvals...")
        test_endpoint('GET', '/admin/ngos/pending', headers=admin_headers, expected_status=200)
    
    # Test 8: Contact form
    print("10. Testing contact form...")
    contact_data = {
        "name": "Test User",
        "email": "test@example.com",
        "message": "This is a test message from the API test script."
    }
    
    test_endpoint('POST', '/contact', data=contact_data, expected_status=201)
    
    # Test 9: Get projects
    print("11. Testing projects endpoint...")
    test_endpoint('GET', '/projects', expected_status=200)
    
    # Test 10: Get leaderboard
    print("12. Testing leaderboard...")
    test_endpoint('GET', '/leaderboard', expected_status=200)
    
    print("=" * 60)
    print("API Tests Completed!")
    print("=" * 60)
    
    print("\nTest Summary:")
    print("- If most tests show ✓ PASS, your backend is working correctly")
    print("- If tests show ✗ FAIL, check the error messages above")
    print("- Make sure MySQL is running and configured correctly")
    print("- Check your .env file for correct database credentials")

if __name__ == "__main__":
    main()