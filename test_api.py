#!/usr/bin/env python3
"""
Quick API test script to verify backend connectivity
"""
import requests
import json

def test_api():
    base_url = "http://192.168.0.107:5000/api"
    
    print("🧪 Testing AquaVision Backend API...")
    print(f"📡 Base URL: {base_url}")
    print("-" * 50)
    
    # Test stations endpoint
    try:
        print("1. Testing /stations endpoint...")
        response = requests.get(f"{base_url}/stations", timeout=10)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success: Found {data.get('count', 0)} stations")
            
            # Show first station as sample
            if data.get('data') and len(data['data']) > 0:
                first_station = data['data'][0]
                print(f"   📍 Sample Station: {first_station.get('name')} - {first_station.get('location')}")
        else:
            print(f"   ❌ Failed: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Connection Error: {e}")
    
    # Test alerts endpoint
    try:
        print("\n2. Testing /alerts endpoint...")
        response = requests.get(f"{base_url}/alerts", timeout=10)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success: Found {len(data.get('data', []))} alerts")
        else:
            print(f"   ❌ Failed: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Connection Error: {e}")
    
    # Test readings endpoint  
    try:
        print("\n3. Testing /readings endpoint...")
        response = requests.get(f"{base_url}/readings", timeout=10)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success: Found {len(data.get('data', []))} readings")
        else:
            print(f"   ❌ Failed: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Connection Error: {e}")
    
    print("\n" + "=" * 50)
    print("🏁 API Test Complete!")

if __name__ == "__main__":
    test_api()