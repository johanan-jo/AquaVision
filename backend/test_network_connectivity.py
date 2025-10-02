#!/usr/bin/env python3
"""
Test if the backend API is accessible from mobile device perspective
"""
import requests
import json

def test_backend_connectivity():
    """Test backend connectivity from mobile perspective"""
    
    test_urls = [
        "http://10.249.21.76:5000",
        "http://10.249.21.76:5000/api/health",
        "http://10.249.21.76:5000/api/auth/login"
    ]
    
    print("🌐 Testing Backend Connectivity")
    print("=" * 50)
    
    for url in test_urls:
        print(f"\nTesting: {url}")
        try:
            if "login" in url:
                # Test login endpoint
                response = requests.post(
                    url,
                    headers={'Content-Type': 'application/json'},
                    json={
                        'username': 'admin',
                        'password': 'AquaVision@2024'
                    },
                    timeout=10
                )
            else:
                # Test GET endpoints
                response = requests.get(url, timeout=10)
            
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                print("✅ SUCCESS - Endpoint accessible")
                try:
                    data = response.json()
                    if "login" in url and 'data' in data:
                        print("✅ Login successful!")
                        print(f"User: {data['data']['user']['full_name']}")
                    elif "health" in url:
                        print(f"✅ API Health: {data['message']}")
                except:
                    print("✅ Response received (non-JSON)")
            else:
                print(f"❌ FAILED - Status {response.status_code}")
                print(f"Response: {response.text[:200]}")
                
        except requests.exceptions.ConnectionError:
            print("❌ CONNECTION ERROR - Cannot reach server")
        except requests.exceptions.Timeout:
            print("❌ TIMEOUT - Server not responding")
        except Exception as e:
            print(f"❌ ERROR: {e}")
    
    print("\n" + "=" * 50)
    print("📱 Mobile App Instructions:")
    print("1. Make sure your phone and computer are on the same WiFi network")
    print("2. Use these credentials in the app:")
    print("   Username: admin")
    print("   Password: AquaVision@2024")
    print("3. If login still fails, check that backend server is running")

if __name__ == "__main__":
    test_backend_connectivity()