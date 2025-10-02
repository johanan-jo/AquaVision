#!/usr/bin/env python3
"""
Complete API and ML Service Test
"""
import requests
import json

def test_main_api():
    print("🔧 Testing Main API (Port 5000)...")
    base_url = "http://192.168.0.107:5000/api"
    
    endpoints = [
        "/stations",
        "/alerts", 
        "/readings",
        "/latest"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=5)
            print(f"   {endpoint:<12} -> Status: {response.status_code} ✅")
        except Exception as e:
            print(f"   {endpoint:<12} -> Error: {str(e)[:50]}... ❌")

def test_ml_service():
    print("\n🤖 Testing ML Service (Port 5001)...")
    base_url = "http://192.168.0.107:5001"
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        print(f"   /health      -> Status: {response.status_code} ✅")
    except Exception as e:
        print(f"   /health      -> Error: {str(e)[:50]}... ❌")
    
    # Test model status
    try:
        response = requests.get(f"{base_url}/ml/model/status", timeout=5)
        print(f"   /ml/model/status -> Status: {response.status_code} ✅")
        if response.status_code == 200:
            data = response.json()
            is_trained = data.get('model_info', {}).get('is_trained', False)
            print(f"   Model Trained: {'Yes' if is_trained else 'No'}")
    except Exception as e:
        print(f"   /ml/model/status -> Error: {str(e)[:50]}... ❌")

def test_flutter_connectivity():
    print("\n📱 Testing Flutter App Connectivity...")
    
    # Test the endpoints that Flutter app uses
    flutter_endpoints = [
        ("http://192.168.0.107:5000/api/stations", "Stations"),
        ("http://192.168.0.107:5000/api/alerts", "Alerts"),
        ("http://192.168.0.107:5001/ml/model/status", "ML Status")
    ]
    
    for url, name in flutter_endpoints:
        try:
            response = requests.get(url, timeout=5)
            print(f"   {name:<12} -> Status: {response.status_code} ✅")
        except Exception as e:
            print(f"   {name:<12} -> Error: Connection failed ❌")

if __name__ == "__main__":
    print("🚀 AquaVision Complete System Test")
    print("=" * 50)
    
    test_main_api()
    test_ml_service() 
    test_flutter_connectivity()
    
    print("\n" + "=" * 50)
    print("✅ Test Complete! Check for any ❌ errors above.")
    print("📋 If all tests pass, your Flutter app should work correctly.")