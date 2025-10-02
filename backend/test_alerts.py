import requests

# Test alerts API
url = "http://localhost:5000/api/alerts"

try:
    response = requests.get(url)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Success! Found {result.get('count', 0)} alerts")
    else:
        print("API failed!")
        
except Exception as e:
    print(f"Error: {e}")