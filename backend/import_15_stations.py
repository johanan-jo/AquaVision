#!/usr/bin/env python3
"""
Import 15 stations with varied DWLR data into the AquaVision database
"""

import pandas as pd
import psycopg2
from datetime import datetime
import os

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'database': 'aquavision_db',
    'user': 'postgres',
    'password': 'yuvanshankar'
}

def connect_database():
    """Connect to PostgreSQL database"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"❌ Database connection error: {e}")
        return None

def clear_existing_data(conn):
    """Clear existing stations and readings data"""
    try:
        cursor = conn.cursor()
        
        print("🗑️  Clearing existing data...")
        
        # Delete in correct order (alerts first, then readings, then stations due to foreign keys)
        cursor.execute("DELETE FROM alerts")
        cursor.execute("DELETE FROM readings")
        cursor.execute("DELETE FROM stations")
        
        # Reset sequences
        cursor.execute("ALTER SEQUENCE stations_id_seq RESTART WITH 1")
        cursor.execute("ALTER SEQUENCE readings_id_seq RESTART WITH 1")
        cursor.execute("ALTER SEQUENCE alerts_id_seq RESTART WITH 1")
        
        conn.commit()
        cursor.close()
        
        print("✅ Existing data cleared successfully")
        return True
        
    except Exception as e:
        print(f"❌ Error clearing data: {e}")
        conn.rollback()
        return False

def import_stations(conn):
    """Import 15 stations into database"""
    try:
        # Load stations data
        if not os.path.exists('stations_15.csv'):
            print("❌ Error: stations_15.csv not found!")
            return False
        
        stations_df = pd.read_csv('stations_15.csv')
        print(f"📊 Loading {len(stations_df)} stations...")
        
        cursor = conn.cursor()
        
        for _, station in stations_df.iterrows():
            insert_query = """
            INSERT INTO stations (id, name, district, state, latitude, longitude, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            
            cursor.execute(insert_query, (
                station['id'],
                station['name'],
                station['district'],
                station['state'],
                station['latitude'],
                station['longitude'],
                datetime.now()
            ))
            
            print(f"   ✅ Station {station['id']}: {station['name']}")
        
        conn.commit()
        cursor.close()
        
        print(f"✅ Successfully imported {len(stations_df)} stations")
        return True
        
    except Exception as e:
        print(f"❌ Error importing stations: {e}")
        conn.rollback()
        return False

def import_readings(conn):
    """Import readings for all 15 stations"""
    try:
        # Load readings data
        if not os.path.exists('readings_15_stations.csv'):
            print("❌ Error: readings_15_stations.csv not found!")
            return False
        
        readings_df = pd.read_csv('readings_15_stations.csv')
        print(f"📊 Loading {len(readings_df)} readings...")
        
        cursor = conn.cursor()
        
        # Process in batches for better performance
        batch_size = 100
        total_batches = len(readings_df) // batch_size + 1
        
        for batch_num in range(total_batches):
            start_idx = batch_num * batch_size
            end_idx = min((batch_num + 1) * batch_size, len(readings_df))
            
            if start_idx >= len(readings_df):
                break
            
            batch_df = readings_df.iloc[start_idx:end_idx]
            
            for _, reading in batch_df.iterrows():
                insert_query = """
                INSERT INTO readings (station_id, date, water_level_m, temperature_c, rainfall_mm, ph, dissolved_oxygen_mg_l, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """
                
                cursor.execute(insert_query, (
                    reading['station_id'],
                    reading['Date'],
                    reading['Water_Level_m'],
                    reading['Temperature_C'],
                    reading['Rainfall_mm'],
                    reading['pH'],
                    reading['Dissolved_Oxygen_mg_L'],
                    datetime.now()
                ))
            
            conn.commit()
            print(f"   📦 Batch {batch_num + 1}/{total_batches} - Imported {len(batch_df)} readings")
        
        cursor.close()
        
        print(f"✅ Successfully imported {len(readings_df)} readings")
        return True
        
    except Exception as e:
        print(f"❌ Error importing readings: {e}")
        conn.rollback()
        return False

def verify_import(conn):
    """Verify the imported data"""
    try:
        cursor = conn.cursor()
        
        # Count stations
        cursor.execute("SELECT COUNT(*) FROM stations")
        station_count = cursor.fetchone()[0]
        
        # Count readings
        cursor.execute("SELECT COUNT(*) FROM readings")
        reading_count = cursor.fetchone()[0]
        
        # Get readings per station
        cursor.execute("""
            SELECT s.id, s.name, COUNT(r.id) as reading_count
            FROM stations s
            LEFT JOIN readings r ON s.id = r.station_id
            GROUP BY s.id, s.name
            ORDER BY s.id
        """)
        
        station_stats = cursor.fetchall()
        
        print(f"\n📈 IMPORT VERIFICATION:")
        print(f"🏢 Total Stations: {station_count}")
        print(f"📊 Total Readings: {reading_count}")
        print(f"📅 Expected Readings per Station: 365")
        
        print(f"\n📍 STATION DETAILS:")
        for station_id, name, readings in station_stats:
            print(f"   Station {station_id}: {name} ({readings} readings)")
        
        # Verify data ranges
        cursor.execute("""
            SELECT 
                MIN(water_level_m) as min_water_level,
                MAX(water_level_m) as max_water_level,
                MIN(temperature_c) as min_temp,
                MAX(temperature_c) as max_temp,
                MIN(rainfall_mm) as min_rainfall,
                MAX(rainfall_mm) as max_rainfall
            FROM readings
        """)
        
        ranges = cursor.fetchone()
        
        print(f"\n📊 DATA RANGES:")
        print(f"   💧 Water Level: {ranges[0]:.2f} - {ranges[1]:.2f} m")
        print(f"   🌡️  Temperature: {ranges[2]:.1f} - {ranges[3]:.1f} °C")
        print(f"   🌧️  Rainfall: {ranges[4]:.1f} - {ranges[5]:.1f} mm")
        
        cursor.close()
        
        # Validate expected counts
        if station_count == 15 and reading_count == 5475:  # 15 stations * 365 readings
            print(f"\n✅ VALIDATION PASSED: All data imported correctly!")
            return True
        else:
            print(f"\n⚠️  VALIDATION WARNING: Expected 15 stations and 5475 readings")
            return False
        
    except Exception as e:
        print(f"❌ Error verifying import: {e}")
        return False

def main():
    """Main import process"""
    print("🌊 AquaVision - 15 Station Database Import")
    print("=" * 50)
    
    # Connect to database
    conn = connect_database()
    if not conn:
        return False
    
    try:
        # Step 1: Clear existing data
        if not clear_existing_data(conn):
            return False
        
        # Step 2: Import stations
        if not import_stations(conn):
            return False
        
        # Step 3: Import readings
        if not import_readings(conn):
            return False
        
        # Step 4: Verify import
        if not verify_import(conn):
            print("⚠️  Import completed with warnings")
        
        print(f"\n🚀 SUCCESS: 15-station database ready!")
        print(f"📱 Next: Update Flutter app and test the system")
        
        return True
        
    except Exception as e:
        print(f"❌ FATAL ERROR: {e}")
        return False
    
    finally:
        conn.close()

if __name__ == "__main__":
    success = main()
    
    if not success:
        print(f"\n💀 IMPORT FAILED")
        print(f"🔧 Check database connection and try again")
    
    print(f"\n" + "=" * 50)