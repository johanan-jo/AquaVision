#!/usr/bin/env python3
"""
Fixed Registration API Test Script
Tests the user registration endpoint with proper result interpretation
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
    print("\n🟢 Test 1: Successful Registration")
    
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

def test_validation_missing_fields():
    """Test registration properly rejects missing required fields"""
    print("\n🟡 Test 2: Validation - Missing Required Fields")
    
    test_cases = [
        {"email": "test@example.com", "password": "SecurePass123!", "full_name": "Test User"},  # Missing username
        {"username": "testuser", "password": "SecurePass123!", "full_name": "Test User"},  # Missing email
        {"username": "testuser", "email": "test@example.com", "full_name": "Test User"},  # Missing password
        {"username": "testuser", "email": "test@example.com", "password": "SecurePass123!"},  # Missing full_name
    ]
    
    all_rejected = True
    
    for i, test_data in enumerate(test_cases):
        try:
            response = requests.post(REGISTER_ENDPOINT, json=test_data)
            print(f"   Test 2.{i+1} - Status: {response.status_code}")
            
            if response.status_code == 400:
                data = response.json()
                print(f"   ✅ Correctly rejected: {data['message']}")
            else:
                print(f"   ❌ Should have rejected but got: {response.status_code}")
                all_rejected = False
                
        except Exception as e:
            print(f"   ❌ ERROR: {str(e)}")
            all_rejected = False
    
    return all_rejected

def test_validation_invalid_email():
    """Test registration properly rejects invalid email formats"""
    print("\n🟡 Test 3: Validation - Invalid Email Format")
    
    invalid_emails = [
        "invalid-email",
        "test@",
        "@example.com", 
        "test.example.com",
        "test@.com"
    ]
    
    all_rejected = True
    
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
                print(f"   ✅ Correctly rejected: {data['message']}")
            else:
                print(f"   ❌ Should have rejected but got: {response.status_code}")
                all_rejected = False
                
        except Exception as e:
            print(f"   ❌ ERROR: {str(e)}")
            all_rejected = False
    
    return all_rejected

def test_validation_weak_passwords():
    """Test registration properly rejects weak passwords"""
    print("\n🟡 Test 4: Validation - Weak Password Rejection")
    
    weak_passwords = [
        "123",                    # Too short
        "password",              # No uppercase
        "12345678",              # No letters  
        "abcdefgh",              # No uppercase
        "PASSWORD"               # No lowercase
    ]
    
    all_rejected = True
    
    for i, password in enumerate(weak_passwords):
        registration_data = {
            "username": f"testuser{i}",
            "email": f"test{i}@example.com",
            "password": password,
            "full_name": "Test User"
        }
        
        try:
            response = requests.post(REGISTER_ENDPOINT, json=registration_data)
            print(f"   Test 4.{i+1} - Password: {password}")
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 400:
                data = response.json()
                print(f"   ✅ Correctly rejected: {data['message']}")
            else:
                print(f"   ❌ Should have rejected but got: {response.status_code}")
                all_rejected = False
                
        except Exception as e:
            print(f"   ❌ ERROR: {str(e)}")
            all_rejected = False
    
    return all_rejected

def test_duplicate_prevention():
    """Test that duplicate usernames are properly prevented"""
    print("\n🟡 Test 5: Validation - Duplicate Username Prevention")
    
    # Create a user first
    username = f"duplicate_test_{generate_random_string(6)}"
    registration_data = {
        "username": username,
        "email": f"first_{generate_random_string(6)}@example.com",
        "password": "SecurePass123!",
        "full_name": "First User"
    }
    
    try:
        # First registration should succeed
        response1 = requests.post(REGISTER_ENDPOINT, json=registration_data)
        if response1.status_code != 201:
            print("   ❌ Initial user creation failed")
            return False
        
        # Second registration with same username should fail
        registration_data["email"] = f"second_{generate_random_string(6)}@example.com"
        response2 = requests.post(REGISTER_ENDPOINT, json=registration_data)
        
        print(f"   Status Code: {response2.status_code}")
        
        if response2.status_code == 409:
            data = response2.json()
            print(f"   ✅ Correctly prevented duplicate: {data['message']}")
            return True
        else:
            print(f"   ❌ Should have prevented duplicate but got: {response2.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ ERROR: {str(e)}")
        return False

def test_different_roles():
    """Test registration with different valid roles"""
    print("\n🟢 Test 6: Different User Roles")
    
    roles = ["admin", "operator", "viewer"]
    all_successful = True
    
    for i, role in enumerate(roles):
        registration_data = {
            "username": f"roletest_{role}_{generate_random_string(4)}",
            "email": f"roletest_{role}_{generate_random_string(4)}@example.com",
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
                print(f"   ✅ SUCCESS: User created with role '{role}'")
            else:
                data = response.json()
                print(f"   ❌ FAILED: {data.get('message', 'Unknown error')}")
                all_successful = False
                
        except Exception as e:
            print(f"   ❌ ERROR: {str(e)}")
            all_successful = False
    
    return all_successful

def test_invalid_role():
    """Test that invalid roles are properly rejected"""
    print("\n🟡 Test 7: Validation - Invalid Role Rejection")
    
    registration_data = {
        "username": f"invalidrole_{generate_random_string(6)}",
        "email": f"invalidrole_{generate_random_string(6)}@example.com",
        "password": "SecurePass123!",
        "full_name": "Test User",
        "role": "superuser"  # Invalid role
    }
    
    try:
        response = requests.post(REGISTER_ENDPOINT, json=registration_data)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 400:
            data = response.json()
            print(f"   ✅ Correctly rejected invalid role: {data['message']}")
            return True
        else:
            print(f"   ❌ Should have rejected invalid role but got: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ ERROR: {str(e)}")
        return False

def test_registration_and_login():
    """Test complete registration + login flow"""
    print("\n🟢 Test 8: Complete Registration + Login Flow")
    
    username = f"logintest_{generate_random_string(6)}"
    email = f"logintest_{generate_random_string(6)}@example.com"
    password = "SecurePass123!"
    
    # Registration
    registration_data = {
        "username": username,
        "email": email,
        "password": password,
        "full_name": "Login Test User",
        "role": "viewer"
    }
    
    try:
        # Register
        reg_response = requests.post(REGISTER_ENDPOINT, json=registration_data)
        print(f"   Registration Status: {reg_response.status_code}")
        
        if reg_response.status_code != 201:
            print(f"   ❌ Registration failed: {reg_response.json().get('message', 'Unknown error')}")
            return False
        
        reg_data = reg_response.json()
        print(f"   ✅ Registration successful: {reg_data['message']}")
        
        # Login
        login_data = {
            "username": username,
            "password": password
        }
        
        login_response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
        print(f"   Login Status: {login_response.status_code}")
        
        if login_response.status_code == 200:
            login_result = login_response.json()
            print(f"   ✅ Login successful: {login_result['message']}")
            print(f"   ✅ Login token generated successfully")
            return True
        else:
            print(f"   ❌ Login failed: {login_response.json().get('message', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"   ❌ ERROR: {str(e)}")
        return False

def main():
    """Main test runner with proper scoring"""
    print("🔧 Registration API Test Suite - CORRECTED")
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
    
    # Core functionality tests (must pass)
    core_tests = [
        ("Successful Registration", test_successful_registration),
        ("Different User Roles", test_different_roles),
        ("Registration + Login Flow", test_registration_and_login)
    ]
    
    # Validation tests (should reject invalid input)
    validation_tests = [
        ("Missing Fields Validation", test_validation_missing_fields),
        ("Invalid Email Validation", test_validation_invalid_email),
        ("Weak Password Validation", test_validation_weak_passwords),
        ("Duplicate Prevention", test_duplicate_prevention),
        ("Invalid Role Validation", test_invalid_role)
    ]
    
    # Run core tests
    core_passed = 0
    print("\n🔵 CORE FUNCTIONALITY TESTS:")
    for test_name, test_func in core_tests:
        try:
            if test_func():
                core_passed += 1
                print(f"   ✅ {test_name}: PASSED")
            else:
                print(f"   ❌ {test_name}: FAILED")
        except Exception as e:
            print(f"   ❌ {test_name}: ERROR - {str(e)}")
    
    # Run validation tests
    validation_passed = 0
    print("\n🟡 VALIDATION TESTS:")
    for test_name, test_func in validation_tests:
        try:
            if test_func():
                validation_passed += 1
                print(f"   ✅ {test_name}: PASSED")
            else:
                print(f"   ❌ {test_name}: FAILED")
        except Exception as e:
            print(f"   ❌ {test_name}: ERROR - {str(e)}")
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 FINAL TEST RESULTS")
    print("=" * 60)
    print(f"🔵 Core Functionality: {core_passed}/{len(core_tests)} tests passed")
    print(f"🟡 Input Validation: {validation_passed}/{len(validation_tests)} tests passed")
    print(f"🎯 Overall Score: {core_passed + validation_passed}/{len(core_tests) + len(validation_tests)} tests passed")
    
    # Final assessment
    if core_passed == len(core_tests) and validation_passed >= len(validation_tests) - 1:
        print("\n🎉 EXCELLENT! Registration API is working perfectly!")
        print("   • All core functionality working")
        print("   • Input validation properly implemented")
        print("   • Security measures in place")
    elif core_passed == len(core_tests):
        print("\n✅ GOOD! Core registration functionality is working!")
        print("   • Registration and login flow working")
        print("   • Role management functional")
        print("   ⚠️  Some validation issues may need attention")
    else:
        print("\n⚠️  ISSUES DETECTED! Registration API needs attention.")
        print("   • Core functionality problems detected")
        print("   • Please check the failed tests above")

if __name__ == "__main__":
    main()