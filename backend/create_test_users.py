#!/usr/bin/env python3
"""
Check users and create test users for login testing
"""
import sys
import os

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def check_and_create_users():
    """Check existing users and create test users"""
    from app import create_app
    from models import db, User
    
    app = create_app()
    
    with app.app_context():
        print("👥 User Database Check")
        print("=" * 40)
        
        # Check existing users
        users = User.query.all()
        print(f"Existing users: {len(users)}")
        
        for user in users:
            print(f"  ID: {user.id}, Username: {user.username}, Email: {user.email}, Role: {user.role}")
        
        # Create test users if none exist
        if len(users) == 0:
            print("\n🔧 Creating test users...")
            
            # Test users data
            test_users = [
                {
                    'username': 'admin',
                    'email': 'admin@aquavision.com',
                    'full_name': 'Admin User',
                    'password': 'Admin123',
                    'role': 'admin'
                },
                {
                    'username': 'farmer',
                    'email': 'farmer@example.com',
                    'full_name': 'Test Farmer',
                    'password': 'Farmer123',
                    'role': 'viewer'
                },
                {
                    'username': 'operator',
                    'email': 'operator@aquavision.com',
                    'full_name': 'System Operator',
                    'password': 'Operator123',
                    'role': 'operator'
                },
                {
                    'username': 'testuser',
                    'email': 'test@test.com',
                    'full_name': 'Test User',
                    'password': 'Test123',
                    'role': 'viewer'
                }
            ]
            
            for user_data in test_users:
                try:
                    user = User(
                        username=user_data['username'],
                        email=user_data['email'],
                        full_name=user_data['full_name'],
                        role=user_data['role']
                    )
                    user.set_password(user_data['password'])
                    
                    db.session.add(user)
                    db.session.commit()
                    
                    print(f"  ✅ Created user: {user_data['username']} ({user_data['email']})")
                    
                except Exception as e:
                    print(f"  ❌ Failed to create user {user_data['username']}: {e}")
                    db.session.rollback()
        
        # Show final user count
        users = User.query.all()
        print(f"\n📊 Total users in database: {len(users)}")
        
        print("\n🔑 Test Login Credentials:")
        print("Username: admin, Password: Admin123")
        print("Username: farmer, Password: Farmer123")
        print("Username: operator, Password: Operator123")
        print("Username: testuser, Password: Test123")
        print("\nYou can also use email instead of username for login.")

if __name__ == "__main__":
    check_and_create_users()