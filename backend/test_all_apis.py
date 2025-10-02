import requests
import json

# Test all backend APIs that the dashboard uses
base_url = "http://localhost:5000"

print("🔍 Testing Backend APIs for Dashboard...")
print("=" * 50)

# Test health check
try:
    response = requests.get(f"{base_url}/")
    print(f"✅ Health Check: {response.status_code} - {response.json()['message']}")
except Exception as e:
    print(f"❌ Health Check Error: {e}")

# Test stations API
try:
    response = requests.get(f"{base_url}/api/stations")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Stations API: {response.status_code} - Found {data.get('count', 0)} stations")
    else:
        print(f"❌ Stations API Error: {response.status_code} - {response.text}")
except Exception as e:
    print(f"❌ Stations API Error: {e}")

# Test alerts API
try:
    response = requests.get(f"{base_url}/api/alerts")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Alerts API: {response.status_code} - Found {data.get('count', 0)} alerts")
    else:
        print(f"❌ Alerts API Error: {response.status_code} - {response.text}")
except Exception as e:
    print(f"❌ Alerts API Error: {e}")

# Test readings API for a specific station
try:
    response = requests.get(f"{base_url}/api/stations/1/readings")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Readings API: {response.status_code} - Found {data.get('count', 0)} readings")
    else:
        print(f"❌ Readings API Error: {response.status_code} - {response.text}")
except Exception as e:
    print(f"❌ Readings API Error: {e}")

# Test analytics API
try:
    response = requests.get(f"{base_url}/api/analytics")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Analytics API: {response.status_code} - Data available")
    else:
        print(f"❌ Analytics API Error: {response.status_code} - {response.text}")
except Exception as e:
    print(f"❌ Analytics API Error: {e}")

print("=" * 50)
print("🏁 API Testing Complete!")