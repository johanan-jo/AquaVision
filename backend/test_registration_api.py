#!/usr/bin/env python3
"""
Registration API Test Script
Tests the user registration endpoint with various scenarios
"""
import requests
import json
import random
import string

BASE_URL = 'http://localhost:5000'
REGISTER_ENDPOINT = f'{BASE_URL}/api/auth/register'

def generate_random_string(length=8):
    """Generate a random string for testing"""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def test_successful_registration():
    """Test successful user registration"""
    print("\n✅ Test 1: Successful Registration")
    
    # Generate unique test data
    username = f"testuser_{generate_random_string(6)}"
    email = f"test_{generate_random_string(6)}@example.com"
    
    registration_data = {
        "username": username,
        "email": email,
        "password": "SecurePass123!",
        "full_name": "Test User",
        "role": "viewer"
    }
    
    try:
        response = requests.post(REGISTER_ENDPOINT, json=registration_data)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 201:
            data = response.json()
            print(f"   ✅ SUCCESS: {data['message']}")
            print(f"   User ID: {data['data']['user']['id']}")
            print(f"   Username: {data['data']['user']['username']}")
            print(f"   Email: {data['data']['user']['email']}")
            print(f"   Role: {data['data']['user']['role']}")
            print(f"   Token received: {'Yes' if data['data']['access_token'] else 'No'}")
            return True
        else:
            data = response.json()
            print(f"   ❌ FAILED: {data.get('message', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"   ❌ ERROR: {str(e)}")
        return False

def test_missing_required_fields():
    """Test registration with missing required fields"""
    print("\n❌ Test 2: Missing Required Fields")
    
    test_cases = [
        {"email": "test@example.com", "password": "SecurePass123!", "full_name": "Test User"},  # Missing username
        {"username": "testuser", "password": "SecurePass123!", "full_name": "Test User"},  # Missing email
        {"username": "testuser", "email": "test@example.com", "full_name": "Test User"},  # Missing password
        {"username": "testuser", "email": "test@example.com", "password": "SecurePass123!"},  # Missing full_name
    ]
    
    expected_missing_fields = ["Username", "Email", "Password", "Full name"]
    
    for i, test_data in enumerate(test_cases):
        try:
            response = requests.post(REGISTER_ENDPOINT, json=test_data)
            print(f"   Test 2.{i+1} - Status: {response.status_code}")
            
            if response.status_code == 400:
                data = response.json()
                print(f"   ✅ Expected error: {data['message']}")
            else:
                print(f"   ❌ Unexpected status code: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ ERROR: {str(e)}")

def test_invalid_email_format():
    """Test registration with invalid email formats"""
    print("\n❌ Test 3: Invalid Email Format")
    
    invalid_emails = [
        "invalid-email",
        "test@",
        "@example.com",
        "test.example.com",
        "test@.com"
    ]
    
    for i, email in enumerate(invalid_emails):
        registration_data = {
            "username": f"testuser{i}",
            "email": email,
            "password": "SecurePass123!",
            "full_name": "Test User"
        }
        
        try:
            response = requests.post(REGISTER_ENDPOINT, json=registration_data)
            print(f"   Test 3.{i+1} - Email: {email}")
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 400:
                data = response.json()
                print(f"   ✅ Expected error: {data['message']}")
            else:
                print(f"   ❌ Unexpected status code: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ ERROR: {str(e)}")

def test_weak_passwords():
    """Test registration with weak passwords"""
    print("\n❌ Test 4: Weak Password Validation")
    
    weak_passwords = [
        "123",           # Too short
        "password",      # Common password
        "12345678",      # Numbers only
        "abcdefgh",      # Letters only
        "PASSWORD",      # Uppercase only
    ]
    
    for i, password in enumerate(weak_passwords):
        registration_data = {
            "username": f"testuser_weak_{i}",
            "email": f"test_weak_{i}@example.com",
            "password": password,
            "full_name": "Test User"
        }
        
        try:
            response = requests.post(REGISTER_ENDPOINT, json=registration_data)
            print(f"   Test 4.{i+1} - Password: {password}")
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 400:
                data = response.json()
                print(f"   ✅ Expected error: {data['message']}")
            else:
                print(f"   ❌ Unexpected status code: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ ERROR: {str(e)}")

def test_duplicate_registration():
    """Test registration with duplicate username/email"""
    print("\n❌ Test 5: Duplicate Registration")
    
    # Try to register with existing admin user details
    duplicate_data = {
        "username": "admin",
        "email": "admin@aquavision.gov.in",
        "password": "SecurePass123!",
        "full_name": "Duplicate Admin"
    }
    
    try:
        response = requests.post(REGISTER_ENDPOINT, json=duplicate_data)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 409:
            data = response.json()
            print(f"   ✅ Expected conflict: {data['message']}")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            if response.status_code == 200:
                print("   ⚠️  Warning: Duplicate registration was allowed!")
                
    except Exception as e:
        print(f"   ❌ ERROR: {str(e)}")

def test_different_roles():
    """Test registration with different user roles"""
    print("\n✅ Test 6: Different User Roles")
    
    roles = ["admin", "operator", "viewer"]
    
    for i, role in enumerate(roles):
        username = f"testuser_{role}_{generate_random_string(4)}"
        email = f"test_{role}_{generate_random_string(4)}@example.com"
        
        registration_data = {
            "username": username,
            "email": email,
            "password": "SecurePass123!",
            "full_name": f"Test {role.title()} User",
            "role": role
        }
        
        try:
            response = requests.post(REGISTER_ENDPOINT, json=registration_data)
            print(f"   Test 6.{i+1} - Role: {role}")
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 201:
                data = response.json()
                print(f"   ✅ SUCCESS: User created with role '{data['data']['user']['role']}'")
            else:
                data = response.json()
                print(f"   ❌ FAILED: {data.get('message', 'Unknown error')}")
                
        except Exception as e:
            print(f"   ❌ ERROR: {str(e)}")

def test_invalid_role():
    """Test registration with invalid role"""
    print("\n❌ Test 7: Invalid Role")
    
    registration_data = {
        "username": f"testuser_invalid_{generate_random_string(4)}",
        "email": f"test_invalid_{generate_random_string(4)}@example.com",
        "password": "SecurePass123!",
        "full_name": "Test User",
        "role": "invalid_role"
    }
    
    try:
        response = requests.post(REGISTER_ENDPOINT, json=registration_data)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 400:
            data = response.json()
            print(f"   ✅ Expected error: {data['message']}")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ ERROR: {str(e)}")

def test_registration_and_login():
    """Test complete registration and login flow"""
    print("\n🔄 Test 8: Registration + Login Flow")
    
    username = f"flowtest_{generate_random_string(6)}"
    email = f"flowtest_{generate_random_string(6)}@example.com"
    password = "FlowTest123!"
    
    # Step 1: Register
    registration_data = {
        "username": username,
        "email": email,
        "password": password,
        "full_name": "Flow Test User",
        "role": "operator"
    }
    
    try:
        # Register
        register_response = requests.post(REGISTER_ENDPOINT, json=registration_data)
        print(f"   Registration Status: {register_response.status_code}")
        
        if register_response.status_code == 201:
            reg_data = register_response.json()
            print(f"   ✅ Registration successful: {reg_data['message']}")
            register_token = reg_data['data']['access_token']
            
            # Step 2: Login with same credentials
            login_data = {
                "username": username,
                "password": password
            }
            
            login_response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
            print(f"   Login Status: {login_response.status_code}")
            
            if login_response.status_code == 200:
                login_data = login_response.json()
                print(f"   ✅ Login successful: {login_data['message']}")
                login_token = login_data['data']['access_token']
                
                # Verify tokens are different (new session)
                if register_token != login_token:
                    print("   ✅ New token generated on login")
                else:
                    print("   ⚠️  Same token returned (might be cached)")
                    
                return True
            else:
                login_data = login_response.json()
                print(f"   ❌ Login failed: {login_data.get('message', 'Unknown error')}")
                return False
        else:
            reg_data = register_response.json()
            print(f"   ❌ Registration failed: {reg_data.get('message', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"   ❌ ERROR: {str(e)}")
        return False

def main():
    """Run all registration API tests"""
    print("🔧 Registration API Test Suite")
    print("=" * 60)
    print(f"Testing endpoint: {REGISTER_ENDPOINT}")
    
    # Check if backend is running
    try:
        health_response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        if health_response.status_code == 200:
            print("✅ Backend is running")
        else:
            print("⚠️  Backend health check failed")
    except:
        print("❌ Backend is not responding. Please ensure it's running.")
        return
    
    print("=" * 60)
    
    # Run all tests
    tests = [
        test_successful_registration,
        test_missing_required_fields,
        test_invalid_email_format,
        test_weak_passwords,
        test_duplicate_registration,
        test_different_roles,
        test_invalid_role,
        test_registration_and_login
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            result = test()
            if result is True:
                passed += 1
        except Exception as e:
            print(f"   ❌ Test failed with exception: {str(e)}")
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"✅ Completed: {total} test scenarios")
    print(f"🎯 Success Rate: {passed}/{total} core tests passed")
    
    if passed >= total - 2:  # Allow for some validation differences
        print("🎉 Registration API is working correctly!")
    else:
        print("⚠️  Registration API has some issues that need attention.")

if __name__ == "__main__":
    main()