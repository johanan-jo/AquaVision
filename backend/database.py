from flask_sqlalchemy import SQLAlchemy
from flask import current_app
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_database_url():
    """Create database URL from environment variables"""
    host = os.getenv('DB_HOST', 'localhost')
    port = os.getenv('DB_PORT', '5432')
    name = os.getenv('DB_NAME', 'aquavision_db')
    user = os.getenv('DB_USER', 'postgres')
    password = os.getenv('DB_PASSWORD', '')
    
    return f"postgresql://{user}:{password}@{host}:{port}/{name}"

def init_database(app):
    """Initialize database with Flask app"""
    from models import db, Station, Reading, Alert
    
    # Configure database
    app.config['SQLALCHEMY_DATABASE_URI'] = create_database_url()
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
    }
    
    # Initialize database
    db.init_app(app)
    
    return db

def create_tables(app):
    """Create all database tables"""
    from models import db, User, Station, Reading, Alert
    
    with app.app_context():
        try:
            # Create all tables
            db.create_all()
            print("✅ Database tables created successfully!")
            return True
        except Exception as e:
            print(f"❌ Error creating tables: {str(e)}")
            return False

def seed_demo_data(app):
    """Seed database with demo data"""
    from models import db, User, Station, Reading, Alert
    from datetime import datetime, timedelta
    import random
    
    with app.app_context():
        try:
            # Create default admin user if it doesn't exist
            admin_user = User.query.filter_by(username='admin').first()
            if not admin_user:
                admin_user = User(
                    username='admin',
                    email='admin@aquavision.gov.in',
                    full_name='System Administrator',
                    role='admin'
                )
                admin_user.set_password('AquaVision@2024')
                db.session.add(admin_user)
                
                # Create demo users
                demo_users = [
                    {
                        'username': 'operator1',
                        'email': 'operator1@aquavision.gov.in',
                        'full_name': 'John Operator',
                        'role': 'operator',
                        'password': 'Operator@123'
                    },
                    {
                        'username': 'viewer1',
                        'email': 'viewer1@aquavision.gov.in',
                        'full_name': 'Jane Viewer',
                        'role': 'viewer',
                        'password': 'Viewer@123'
                    }
                ]
                
                for user_data in demo_users:
                    user = User(
                        username=user_data['username'],
                        email=user_data['email'],
                        full_name=user_data['full_name'],
                        role=user_data['role']
                    )
                    user.set_password(user_data['password'])
                    db.session.add(user)
                
                db.session.commit()
                print("✅ Created default users (admin, operator1, viewer1)")
            
            # Check if stations already exist
            if Station.query.count() > 0:
                print("Demo data already exists, skipping seeding...")
                return True
            
            # Create demo stations
            stations_data = [
                {
                    'name': 'Delhi Central Station',
                    'location': 'Connaught Place, New Delhi',
                    'latitude': 28.6315,
                    'longitude': 77.2167,
                    'state': 'Delhi',
                    'district': 'Central Delhi'
                },
                {
                    'name': 'Mumbai Coastal Station',
                    'location': 'Bandra West, Mumbai',
                    'latitude': 19.0596,
                    'longitude': 72.8295,
                    'state': 'Maharashtra',
                    'district': 'Mumbai'
                },
                {
                    'name': 'Bangalore Tech Hub',
                    'location': 'Electronic City, Bangalore',
                    'latitude': 12.8456,
                    'longitude': 77.6963,
                    'state': 'Karnataka',
                    'district': 'Bangalore Urban'
                },
                {
                    'name': 'Chennai Industrial Zone',
                    'location': 'Guindy, Chennai',
                    'latitude': 13.0101,
                    'longitude': 80.2209,
                    'state': 'Tamil Nadu',
                    'district': 'Chennai'
                },
                {
                    'name': 'Hyderabad IT Corridor',
                    'location': 'HITEC City, Hyderabad',
                    'latitude': 17.4489,
                    'longitude': 78.3908,
                    'state': 'Telangana',
                    'district': 'Hyderabad'
                },
                {
                    'name': 'Pune Agricultural Zone',
                    'location': 'Kharadi, Pune',
                    'latitude': 18.5679,
                    'longitude': 73.9143,
                    'state': 'Maharashtra',
                    'district': 'Pune'
                }
            ]
            
            # Insert stations
            stations = []
            for station_data in stations_data:
                station = Station(**station_data)
                db.session.add(station)
                stations.append(station)
            
            db.session.commit()
            print(f"✅ Created {len(stations)} demo stations")
            
            # Create demo readings for last 30 days
            base_water_levels = [15.2, 8.7, 22.1, 6.3, 18.9, 12.4]  # Base levels for each station
            
            for i, station in enumerate(stations):
                base_level = base_water_levels[i]
                
                for day in range(30):
                    date = datetime.utcnow() - timedelta(days=day)
                    
                    # Add some random variation
                    water_level = base_level + random.uniform(-2, 2)
                    temperature = random.uniform(20, 35)
                    rainfall = random.uniform(0, 10) if random.random() > 0.7 else 0
                    ph = random.uniform(6.5, 8.5)
                    dissolved_oxygen = random.uniform(5, 12)
                    depth = 50 - water_level  # Assuming 50m total depth
                    
                    # Determine quality based on water level
                    if water_level > 15:
                        quality = 'Good'
                    elif water_level > 10:
                        quality = 'Fair'
                    else:
                        quality = 'Poor'
                    
                    reading = Reading(
                        station_id=station.id,
                        date=date,
                        water_level_m=round(water_level, 2),
                        temperature_c=round(temperature, 1),
                        rainfall_mm=round(rainfall, 1),
                        ph=round(ph, 2),
                        dissolved_oxygen_mg_l=round(dissolved_oxygen, 1),
                        depth_m=round(depth, 2),
                        quality=quality
                    )
                    db.session.add(reading)
            
            db.session.commit()
            print(f"✅ Created demo readings for last 30 days")
            
            # Create some demo alerts
            alerts_data = [
                {
                    'station_id': 4,  # Chennai
                    'alert_type': 'drought',
                    'severity': 'critical',
                    'title': 'Critical Water Level Alert',
                    'message': 'Water level has dropped below critical threshold. Immediate attention required.'
                },
                {
                    'station_id': 2,  # Mumbai
                    'alert_type': 'recharge',
                    'severity': 'medium',
                    'title': 'Recharge Opportunity Detected',
                    'message': 'Recent rainfall provides excellent groundwater recharge opportunity.'
                },
                {
                    'station_id': 1,  # Delhi
                    'alert_type': 'maintenance',
                    'severity': 'low',
                    'title': 'Scheduled Maintenance',
                    'message': 'Station maintenance scheduled for tomorrow 10:00 AM - 2:00 PM.',
                    'is_read': True
                }
            ]
            
            for alert_data in alerts_data:
                alert = Alert(**alert_data)
                db.session.add(alert)
            
            db.session.commit()
            print(f"✅ Created {len(alerts_data)} demo alerts")
            
            return True
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error seeding demo data: {str(e)}")
            return False

def test_database_connection():
    """Test database connection"""
    try:
        from sqlalchemy import create_engine, text
        
        engine = create_engine(create_database_url())
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✅ Database connection successful!")
            return True
    except Exception as e:
        print(f"❌ Database connection failed: {str(e)}")
        return False