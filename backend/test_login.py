import requests
import json

# Test login API
url = "http://localhost:5000/api/auth/login"
data = {
    "username": "admin",
    "password": "AquaVision@2024"
}

try:
    response = requests.post(url, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Login successful! Token: {result.get('access_token', 'No token')}")
    else:
        print("Login failed!")
        
except Exception as e:
    print(f"Error: {e}")