#!/usr/bin/env python3
"""
Test authentication specifically
"""
import requests

BASE_URL = 'http://localhost:5000'

def test_auth():
    """Test authentication endpoint"""
    print("🔐 Testing Authentication...")
    
    # Test login
    auth_data = {
        "username": "admin",
        "password": "AquaVision@2024"
    }
    
    try:
        response = requests.post(f'{BASE_URL}/api/auth/login', json=auth_data)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Authentication successful!")
            token = data['data']['access_token']
            print(f"Token received: {token[:50]}...")
            
            # Test using the token
            headers = {'Authorization': f'Bearer {token}'}
            test_response = requests.get(f'{BASE_URL}/api/stations', headers=headers)
            print(f"Authenticated request status: {test_response.status_code}")
            
        else:
            print("❌ Authentication failed!")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_auth()