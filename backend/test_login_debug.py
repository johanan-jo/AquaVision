#!/usr/bin/env python3
"""
Test login API directly to debug login issues
"""
import requests
import json

def test_login_api():
    """Test the login API with various credentials"""
    base_url = "http://localhost:5000/api/auth"
    
    # Test cases
    test_cases = [
        {
            "name": "Admin user with username",
            "username": "admin",
            "password": "AquaVision@2024"  # Correct admin password
        },
        {
            "name": "Admin user with email", 
            "username": "admin@aquavision.gov.in",
            "password": "AquaVision@2024"
        },
        {
            "name": "Operator user",
            "username": "operator1",
            "password": "Operator@123"  # Correct operator password
        },
        {
            "name": "Viewer user",
            "username": "viewer1", 
            "password": "Viewer@123"  # Correct viewer password
        }
    ]
    
    print("🔐 Testing Login API")
    print("=" * 50)
    
    for test_case in test_cases:
        print(f"\nTesting: {test_case['name']}")
        print(f"Username: {test_case['username']}")
        print(f"Password: {test_case['password']}")
        
        try:
            response = requests.post(
                f"{base_url}/login",
                headers={'Content-Type': 'application/json'},
                json={
                    'username': test_case['username'],
                    'password': test_case['password']
                },
                timeout=10
            )
            
            print(f"Status Code: {response.status_code}")
            
            try:
                data = response.json()
                print(f"Response: {json.dumps(data, indent=2)}")
            except:
                print(f"Response Text: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Connection Error - Backend server may not be running")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print("-" * 30)

if __name__ == "__main__":
    test_login_api()