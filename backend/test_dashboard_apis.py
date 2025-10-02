#!/usr/bin/env python3
"""
Test specific API endpoints that the mobile app uses
"""
import requests
import json

def test_dashboard_apis():
    """Test the APIs that the dashboard screen uses"""
    
    base_url = "http://10.249.21.76:5000/api"
    
    test_endpoints = [
        f"{base_url}/stations",
        f"{base_url}/stations/1/readings?days=30&limit=100", 
        f"{base_url}/alerts"
    ]
    
    print("📊 Testing Dashboard API Endpoints")
    print("=" * 60)
    
    for endpoint in test_endpoints:
        print(f"\nTesting: {endpoint}")
        try:
            response = requests.get(endpoint, timeout=10)
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                print("✅ SUCCESS")
                try:
                    data = response.json()
                    print(f"Response structure: {list(data.keys())}")
                    if 'data' in data:
                        if isinstance(data['data'], list):
                            print(f"Data items count: {len(data['data'])}")
                            if data['data']:
                                print(f"First item keys: {list(data['data'][0].keys())}")
                        else:
                            print(f"Data type: {type(data['data'])}")
                    print(f"Status field: {data.get('status', 'Not found')}")
                except Exception as e:
                    print(f"JSON parsing error: {e}")
                    print(f"Raw response: {response.text[:200]}")
            else:
                print(f"❌ FAILED")
                print(f"Response: {response.text[:200]}")
                
        except Exception as e:
            print(f"❌ ERROR: {e}")
    
    print("\n" + "=" * 60)
    print("🔍 If any endpoints failed, the dashboard will show errors")

if __name__ == "__main__":
    test_dashboard_apis()