#!/usr/bin/env python3
"""
Check database state after import
"""
import sys
import os

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def check_database_state():
    """Check the current state of the database"""
    from app import create_app
    from models import db, Station, Reading, Alert
    
    app = create_app()
    
    with app.app_context():
        print("🔍 Database State Check")
        print("=" * 40)
        
        # Check stations
        stations = Station.query.all()
        print(f"Stations: {len(stations)}")
        for station in stations:
            print(f"  ID: {station.id}, Name: {station.name}")
        
        # Check readings
        readings = Reading.query.all()
        print(f"\nReadings: {len(readings)}")
        
        # Show some sample readings
        sample_readings = Reading.query.limit(5).all()
        print("Sample readings:")
        for reading in sample_readings:
            print(f"  Station ID: {reading.station_id}, Date: {reading.date}, Water Level: {reading.water_level_m}m")
        
        # Check alerts
        alerts = Alert.query.all()
        print(f"\nAlerts: {len(alerts)}")
        
        # Check readings by station
        print("\nReadings by station:")
        for station in stations:
            count = Reading.query.filter_by(station_id=station.id).count()
            print(f"  {station.name}: {count} readings")

if __name__ == "__main__":
    check_database_state()