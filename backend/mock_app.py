from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import os

def create_mock_app():
    """Create Flask app with mock data (no database required)"""
    app = Flask(__name__)
    CORS(app)
    
    # Mock users for testing
    mock_users = {
        'admin': {
            'id': 1,
            'username': 'admin',
            'email': 'admin@aquavision.gov.in',
            'full_name': 'System Administrator',
            'role': 'admin',
            'password': 'AquaVision@2024'
        },
        'operator1': {
            'id': 2,
            'username': 'operator1',
            'email': 'operator1@aquavision.gov.in',
            'full_name': 'John Operator',
            'role': 'operator',
            'password': 'Operator@123'
        },
        'viewer1': {
            'id': 3,
            'username': 'viewer1',
            'email': 'viewer1@aquavision.gov.in',
            'full_name': 'Jane Viewer',
            'role': 'viewer',
            'password': 'Viewer@123'
        }
    }
    
    # Mock data
    mock_stations = [
        {
            'id': 1,
            'name': 'Delhi Central Station',
            'location': 'Connaught Place, New Delhi',
            'latitude': 28.6315,
            'longitude': 77.2167,
            'state': 'Delhi',
            'district': 'Central Delhi',
            'status': 'active',
            'created_at': '2024-01-01T00:00:00',
            'latest_reading': {
                'water_level_m': 15.2,
                'quality': 'Good',
                'temperature_c': 25.5,
                'date': '2024-12-07T10:00:00'
            }
        },
        {
            'id': 2,
            'name': 'Mumbai Coastal Station',
            'location': 'Bandra West, Mumbai',
            'latitude': 19.0596,
            'longitude': 72.8295,
            'state': 'Maharashtra',
            'district': 'Mumbai',
            'status': 'active',
            'created_at': '2024-01-01T00:00:00',
            'latest_reading': {
                'water_level_m': 8.7,
                'quality': 'Fair',
                'temperature_c': 28.2,
                'date': '2024-12-07T10:00:00'
            }
        }
    ]
    
    mock_readings = [
        {
            'id': 1,
            'station_id': 1,
            'station_name': 'Delhi Central Station',
            'date': '2024-12-07T10:00:00',
            'water_level_m': 15.2,
            'temperature_c': 25.5,
            'rainfall_mm': 0.0,
            'ph': 7.5,
            'dissolved_oxygen_mg_l': 8.2,
            'depth_m': 34.8,
            'quality': 'Good'
        },
        {
            'id': 2,
            'station_id': 2,
            'station_name': 'Mumbai Coastal Station',
            'date': '2024-12-07T10:00:00',
            'water_level_m': 8.7,
            'temperature_c': 28.2,
            'rainfall_mm': 2.5,
            'ph': 7.8,
            'dissolved_oxygen_mg_l': 6.9,
            'depth_m': 41.3,
            'quality': 'Fair'
        }
    ]
    
    mock_alerts = [
        {
            'id': 1,
            'station_id': 2,
            'station_name': 'Mumbai Coastal Station',
            'alert_type': 'quality',
            'severity': 'medium',
            'title': 'Water Quality Alert',
            'message': 'Water quality has dropped to Fair level. Monitoring recommended.',
            'is_read': False,
            'created_at': '2024-12-07T09:30:00'
        }
    ]
    
    @app.route('/')
    def health_check():
        return jsonify({
            'status': 'success',
            'message': 'AquaVision Backend API is running! (Mock Mode)',
            'version': '1.0.0',
            'timestamp': datetime.utcnow().isoformat(),
            'mode': 'mock_data'
        })
    
    @app.route('/api/stations')
    def get_stations():
        return jsonify({
            'status': 'success',
            'data': mock_stations,
            'count': len(mock_stations)
        })
    
    @app.route('/api/readings')
    def get_readings():
        return jsonify({
            'status': 'success',
            'data': mock_readings,
            'count': len(mock_readings)
        })
    
    @app.route('/api/latest')
    def get_latest():
        return jsonify({
            'status': 'success',
            'data': [
                {
                    'station_id': 1,
                    'station_name': 'Delhi Central Station',
                    'location': 'Connaught Place, New Delhi',
                    'latitude': 28.6315,
                    'longitude': 77.2167,
                    'state': 'Delhi',
                    'reading': mock_readings[0]
                },
                {
                    'station_id': 2,
                    'station_name': 'Mumbai Coastal Station',
                    'location': 'Bandra West, Mumbai',
                    'latitude': 19.0596,
                    'longitude': 72.8295,
                    'state': 'Maharashtra',
                    'reading': mock_readings[1]
                }
            ],
            'count': 2
        })
    
    @app.route('/api/alerts')
    def get_alerts():
        return jsonify({
            'status': 'success',
            'data': mock_alerts,
            'count': len(mock_alerts)
        })
    
    @app.route('/api/stats')
    def get_stats():
        return jsonify({
            'status': 'success',
            'data': {
                'total_stations': 2,
                'active_stations': 2,
                'total_readings': 60,
                'unread_alerts': 1,
                'quality_distribution': {
                    'Good': 1,
                    'Fair': 1,
                    'Poor': 0
                },
                'last_updated': datetime.utcnow().isoformat()
            }
        })
    
    # Auth endpoints
    @app.route('/api/auth/register', methods=['POST'])
    def register():
        data = request.get_json()
        
        # Simple validation
        if not all(k in data for k in ['username', 'email', 'password', 'full_name']):
            return jsonify({
                'status': 'error',
                'message': 'Missing required fields'
            }), 400
        
        # Check if user exists
        if data['username'] in mock_users:
            return jsonify({
                'status': 'error',
                'message': 'Username already exists'
            }), 409
        
        # Create new user
        new_user_id = len(mock_users) + 1
        mock_users[data['username']] = {
            'id': new_user_id,
            'username': data['username'],
            'email': data['email'],
            'full_name': data['full_name'],
            'role': data.get('role', 'viewer'),
            'password': data['password']
        }
        
        user_data = mock_users[data['username']].copy()
        del user_data['password']  # Don't return password
        
        return jsonify({
            'status': 'success',
            'message': 'User registered successfully',
            'data': {
                'user': user_data,
                'access_token': 'mock-token-' + str(new_user_id)
            }
        }), 201
    
    @app.route('/api/auth/login', methods=['POST'])
    def login():
        data = request.get_json()
        
        if not data.get('username') or not data.get('password'):
            return jsonify({
                'status': 'error',
                'message': 'Username and password are required'
            }), 400
        
        username = data['username']
        password = data['password']
        
        # Check credentials
        user = mock_users.get(username)
        if not user or user['password'] != password:
            return jsonify({
                'status': 'error',
                'message': 'Invalid username or password'
            }), 401
        
        user_data = user.copy()
        del user_data['password']  # Don't return password
        
        return jsonify({
            'status': 'success',
            'message': 'Login successful',
            'data': {
                'user': user_data,
                'access_token': 'mock-token-' + str(user['id'])
            }
        }), 200
    
    return app

if __name__ == '__main__':
    app = create_mock_app()
    print("\n🌊 AquaVision Backend (Mock Mode)")
    print("📊 Dashboard: http://localhost:5001")
    print("🔗 API Base: http://localhost:5001/api")
    print("📱 Ready for Flutter frontend integration!")
    
    app.run(host='0.0.0.0', port=5001, debug=True)