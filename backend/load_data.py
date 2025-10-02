import pandas as pd
import os
import argparse
from datetime import datetime, timedelta
from sqlalchemy import create_engine
import random

def load_environment():
    """Load environment variables"""
    from dotenv import load_dotenv
    load_dotenv()

def create_database_url():
    """Create database URL from environment variables"""
    host = os.getenv('DB_HOST', 'localhost')
    port = os.getenv('DB_PORT', '5432')
    name = os.getenv('DB_NAME', 'aquavision_db')
    user = os.getenv('DB_USER', 'postgres')
    password = os.getenv('DB_PASSWORD', '')
    
    return f"postgresql://{user}:{password}@{host}:{port}/{name}"

def create_sample_stations_csv():
    """Create sample stations CSV file for demonstration"""
    stations_data = [
        {
            'name': 'Delhi NCR Central Station',
            'location': 'Connaught Place, New Delhi',
            'latitude': 28.6315,
            'longitude': 77.2167,
            'state': 'Delhi',
            'district': 'Central Delhi',
            'status': 'active'
        },
        {
            'name': 'Mumbai Western Suburbs',
            'location': 'Bandra West, Mumbai',
            'latitude': 19.0596,
            'longitude': 72.8295,
            'state': 'Maharashtra',
            'district': 'Mumbai',
            'status': 'active'
        },
        {
            'name': 'Bangalore Electronic City',
            'location': 'Electronic City Phase 1',
            'latitude': 12.8456,
            'longitude': 77.6963,
            'state': 'Karnataka',
            'district': 'Bangalore Urban',
            'status': 'active'
        },
        {
            'name': 'Chennai Guindy Industrial',
            'location': 'Guindy Industrial Estate',
            'latitude': 13.0101,
            'longitude': 80.2209,
            'state': 'Tamil Nadu',
            'district': 'Chennai',
            'status': 'active'
        },
        {
            'name': 'Hyderabad HITEC City',
            'location': 'HITEC City, Madhapur',
            'latitude': 17.4489,
            'longitude': 78.3908,
            'state': 'Telangana',
            'district': 'Hyderabad',
            'status': 'active'
        },
        {
            'name': 'Pune Kharadi IT Hub',
            'location': 'Kharadi, Pune',
            'latitude': 18.5679,
            'longitude': 73.9143,
            'state': 'Maharashtra',
            'district': 'Pune',
            'status': 'active'
        },
        {
            'name': 'Kolkata Salt Lake City',
            'location': 'Sector V, Salt Lake',
            'latitude': 22.5726,
            'longitude': 88.3639,
            'state': 'West Bengal',
            'district': 'Kolkata',
            'status': 'active'
        },
        {
            'name': 'Ahmedabad SG Highway',
            'location': 'SG Highway, Ahmedabad',
            'latitude': 23.0225,
            'longitude': 72.5714,
            'state': 'Gujarat',
            'district': 'Ahmedabad',
            'status': 'active'
        },
        {
            'name': 'Jaipur Malviya Nagar',
            'location': 'Malviya Nagar, Jaipur',
            'latitude': 26.8467,
            'longitude': 75.7794,
            'state': 'Rajasthan',
            'district': 'Jaipur',
            'status': 'active'
        },
        {
            'name': 'Kochi Marine Drive',
            'location': 'Marine Drive, Ernakulam',
            'latitude': 9.9312,
            'longitude': 76.2673,
            'state': 'Kerala',
            'district': 'Ernakulam',
            'status': 'active'
        }
    ]
    
    df = pd.DataFrame(stations_data)
    df.to_csv('sample_stations.csv', index=False)
    print(f"✅ Created sample_stations.csv with {len(stations_data)} stations")
    return df

def create_sample_readings_csv(stations_df):
    """Create sample readings CSV with realistic data patterns"""
    readings_data = []
    
    # Base water levels for different regions (realistic for India)
    base_levels = {
        'Delhi': 25.0,
        'Mumbai': 15.0,
        'Bangalore': 20.0,
        'Chennai': 12.0,
        'Hyderabad': 18.0,
        'Pune': 22.0,
        'Kolkata': 8.0,
        'Ahmedabad': 30.0,
        'Jaipur': 35.0,
        'Kochi': 5.0
    }
    
    # Generate 90 days of data
    for station_idx, station in stations_df.iterrows():
        station_name = station['name'].split()[0]  # Get city name
        base_level = base_levels.get(station_name, 20.0)
        
        for day in range(90):
            date = datetime.utcnow() - timedelta(days=day)
            
            # Simulate seasonal patterns
            seasonal_factor = 1 + 0.3 * (day % 365) / 365  # Simple seasonal variation
            monsoon_factor = 1.2 if 150 < (day % 365) < 240 else 0.8  # Monsoon effect
            
            # Calculate water level with variations
            water_level = base_level * seasonal_factor * monsoon_factor
            water_level += random.uniform(-3, 3)  # Daily variation
            water_level = max(2, min(50, water_level))  # Realistic bounds
            
            # Related parameters
            temperature = random.uniform(18, 42)  # Indian temperature range
            rainfall = 0
            if random.random() > 0.8:  # 20% chance of rain
                rainfall = random.uniform(0, 25)
            
            ph = random.uniform(6.8, 8.2)
            dissolved_oxygen = random.uniform(4, 10)
            depth = 60 - water_level  # Assuming 60m total depth
            
            # Determine quality based on multiple factors
            quality_score = 0
            if water_level > 15:
                quality_score += 3
            elif water_level > 8:
                quality_score += 2
            else:
                quality_score += 1
            
            if 7.0 <= ph <= 8.0:
                quality_score += 2
            elif 6.5 <= ph <= 8.5:
                quality_score += 1
            
            if dissolved_oxygen > 6:
                quality_score += 1
            
            if quality_score >= 5:
                quality = 'Good'
            elif quality_score >= 3:
                quality = 'Fair'
            else:
                quality = 'Poor'
            
            readings_data.append({
                'station_name': station['name'],
                'date': date.strftime('%Y-%m-%d %H:%M:%S'),
                'water_level_m': round(water_level, 2),
                'temperature_c': round(temperature, 1),
                'rainfall_mm': round(rainfall, 1),
                'ph': round(ph, 2),
                'dissolved_oxygen_mg_l': round(dissolved_oxygen, 1),
                'depth_m': round(depth, 2),
                'quality': quality
            })
    
    df = pd.DataFrame(readings_data)
    df.to_csv('sample_readings.csv', index=False)
    print(f"✅ Created sample_readings.csv with {len(readings_data)} readings")
    return df

def load_stations_from_csv(csv_file, engine):
    """Load stations from CSV into database"""
    try:
        df = pd.read_csv(csv_file)
        
        # Load into database
        df.to_sql('stations', engine, if_exists='append', index=False, method='multi')
        print(f"✅ Loaded {len(df)} stations from {csv_file}")
        return len(df)
        
    except Exception as e:
        print(f"❌ Error loading stations: {str(e)}")
        return 0

def load_readings_from_csv(csv_file, engine):
    """Load readings from CSV into database"""
    try:
        df = pd.read_csv(csv_file)
        
        # Convert date string to datetime
        df['date'] = pd.to_datetime(df['date'])
        
        # Get station IDs from database
        stations_df = pd.read_sql("SELECT id, name FROM stations", engine)
        station_map = dict(zip(stations_df['name'], stations_df['id']))
        
        # Map station names to IDs
        df['station_id'] = df['station_name'].map(station_map)
        
        # Remove rows without valid station_id
        df = df.dropna(subset=['station_id'])
        df['station_id'] = df['station_id'].astype(int)
        
        # Remove station_name column
        df = df.drop('station_name', axis=1)
        
        # Load into database
        df.to_sql('readings', engine, if_exists='append', index=False, method='multi')
        print(f"✅ Loaded {len(df)} readings from {csv_file}")
        return len(df)
        
    except Exception as e:
        print(f"❌ Error loading readings: {str(e)}")
        return 0

def generate_alerts(engine):
    """Generate realistic alerts based on current data"""
    try:
        # Get stations with concerning water levels
        query = """
        SELECT s.id, s.name, r.water_level_m, r.quality, r.date
        FROM stations s
        JOIN readings r ON s.id = r.station_id
        WHERE r.date = (
            SELECT MAX(date) FROM readings r2 WHERE r2.station_id = s.id
        )
        """
        
        latest_readings = pd.read_sql(query, engine)
        alerts_data = []
        
        for _, row in latest_readings.iterrows():
            station_id = row['id']
            station_name = row['name']
            water_level = row['water_level_m']
            quality = row['quality']
            
            # Critical water level alert
            if water_level < 10:
                alerts_data.append({
                    'station_id': station_id,
                    'alert_type': 'drought',
                    'severity': 'critical',
                    'title': f'Critical Water Level - {station_name}',
                    'message': f'Water level has dropped to {water_level}m. Immediate attention required.',
                    'is_read': False
                })
            
            # Poor quality alert
            elif quality == 'Poor':
                alerts_data.append({
                    'station_id': station_id,
                    'alert_type': 'quality',
                    'severity': 'medium',
                    'title': f'Water Quality Alert - {station_name}',
                    'message': f'Water quality has degraded to Poor. Investigation recommended.',
                    'is_read': False
                })
            
            # Maintenance alert (random)
            elif random.random() > 0.8:
                alerts_data.append({
                    'station_id': station_id,
                    'alert_type': 'maintenance',
                    'severity': 'low',
                    'title': f'Maintenance Due - {station_name}',
                    'message': f'Routine maintenance scheduled for this station.',
                    'is_read': random.choice([True, False])
                })
        
        if alerts_data:
            alerts_df = pd.DataFrame(alerts_data)
            alerts_df.to_sql('alerts', engine, if_exists='append', index=False)
            print(f"✅ Generated {len(alerts_data)} alerts")
        
        return len(alerts_data)
        
    except Exception as e:
        print(f"❌ Error generating alerts: {str(e)}")
        return 0

def main():
    """Main data loading function"""
    parser = argparse.ArgumentParser(description='Load data into AquaVision database')
    parser.add_argument('--stations', help='Path to stations CSV file')
    parser.add_argument('--readings', help='Path to readings CSV file')
    parser.add_argument('--create-samples', action='store_true', help='Create sample CSV files')
    parser.add_argument('--generate-alerts', action='store_true', help='Generate alerts based on data')
    
    args = parser.parse_args()
    
    # Load environment variables
    load_environment()
    
    try:
        # Create database connection
        engine = create_engine(create_database_url())
        print("✅ Connected to database")
        
        total_loaded = 0
        
        # Create sample files if requested
        if args.create_samples:
            stations_df = create_sample_stations_csv()
            create_sample_readings_csv(stations_df)
            print("\n📁 Sample CSV files created!")
            print("   - sample_stations.csv")
            print("   - sample_readings.csv")
            print("\nRun the following to load them:")
            print("   python load_data.py --stations sample_stations.csv --readings sample_readings.csv")
            return
        
        # Load stations
        if args.stations:
            if os.path.exists(args.stations):
                stations_loaded = load_stations_from_csv(args.stations, engine)
                total_loaded += stations_loaded
            else:
                print(f"❌ Stations file not found: {args.stations}")
        
        # Load readings
        if args.readings:
            if os.path.exists(args.readings):
                readings_loaded = load_readings_from_csv(args.readings, engine)
                total_loaded += readings_loaded
            else:
                print(f"❌ Readings file not found: {args.readings}")
        
        # Generate alerts
        if args.generate_alerts:
            alerts_generated = generate_alerts(engine)
            total_loaded += alerts_generated
        
        if total_loaded > 0:
            print(f"\n🎉 Successfully loaded {total_loaded} records!")
            print("Backend is ready to serve data to the Flutter frontend.")
        else:
            print("\n📝 Usage Examples:")
            print("   python load_data.py --create-samples")
            print("   python load_data.py --stations stations.csv --readings readings.csv")
            print("   python load_data.py --generate-alerts")
            
    except Exception as e:
        print(f"❌ Database connection failed: {str(e)}")
        print("Make sure PostgreSQL is running and check your .env file")

if __name__ == '__main__':
    main()