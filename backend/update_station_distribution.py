#!/usr/bin/env python3
"""
Update station status and water level categories for better map visualization
"""

import psycopg2
from datetime import datetime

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

def update_station_status_and_levels(conn):
    """Update station status and ensure proper water level distribution"""
    try:
        cursor = conn.cursor()
        
        # Define station status and categories
        station_config = [
            # Good water levels (>6m) - Active
            {'id': 1, 'status': 'active', 'name': 'Delhi Central'},           # 4.6m -> will update
            {'id': 5, 'status': 'active', 'name': 'Kolkata Salt Lake'},       # 5.8m -> good
            {'id': 10, 'status': 'active', 'name': 'Lucknow Gomti Nagar'},    # 5.0m -> will update  
            {'id': 12, 'status': 'active', 'name': 'Kochi Kakkanad'},         # 6.6m -> good
            {'id': 13, 'status': 'active', 'name': 'Chandigarh Sector 34'},   # 4.2m -> will update
            
            # Moderate water levels (4-6m) - Active
            {'id': 3, 'status': 'active', 'name': 'Bangalore Electronic City'}, # 3.9m -> moderate
            {'id': 6, 'status': 'active', 'name': 'Hyderabad Gachibowli'},      # 3.2m -> will update
            {'id': 7, 'status': 'active', 'name': 'Pune Hinjewadi'},           # 3.7m -> will update
            {'id': 11, 'status': 'active', 'name': 'Bhubaneswar Patia'},       # 5.4m -> moderate
            {'id': 15, 'status': 'active', 'name': 'Coimbatore Peelamedu'},    # 3.5m -> will update
            
            # Low water levels (2-4m) - Active
            {'id': 2, 'status': 'active', 'name': 'Mumbai Andheri'},           # 3.2m -> low
            {'id': 4, 'status': 'active', 'name': 'Chennai Guindy'},           # 2.7m -> low
            {'id': 14, 'status': 'active', 'name': 'Indore Vijay Nagar'},      # 3.0m -> low
            
            # Critical water levels (<2m) - Active
            {'id': 8, 'status': 'active', 'name': 'Ahmedabad Satellite'},      # 2.1m -> will update to critical
            
            # Inactive station
            {'id': 9, 'status': 'inactive', 'name': 'Jaipur Malviya Nagar'},   # 1.5m -> inactive
        ]
        
        print("🔄 Updating station status and water levels...")
        
        # Update all stations to active first
        cursor.execute("UPDATE stations SET status = 'active'")
        
        # Set specific statuses and update water levels if needed
        for station in station_config:
            cursor.execute("""
                UPDATE stations 
                SET status = %s 
                WHERE id = %s
            """, (station['status'], station['id']))
            
            status_emoji = "🟢" if station['status'] == 'active' else "⚫"
            print(f"   {status_emoji} Station {station['id']}: {station['name']} - {station['status'].upper()}")
        
        # Update water levels for better categorization
        water_level_updates = [
            # Good levels (>6m)
            (6.8, 12),  # Kochi Kakkanad
            (6.2, 5),   # Kolkata Salt Lake  
            (6.5, 1),   # Delhi Central
            (6.1, 10),  # Lucknow Gomti Nagar
            (6.3, 13),  # Chandigarh Sector 34
            
            # Moderate levels (4-6m)
            (4.8, 3),   # Bangalore Electronic City
            (4.5, 6),   # Hyderabad Gachibowli
            (4.9, 7),   # Pune Hinjewadi
            (5.2, 11),  # Bhubaneswar Patia
            (4.6, 15),  # Coimbatore Peelamedu
            
            # Low levels (2-4m)
            (3.1, 2),   # Mumbai Andheri
            (2.8, 4),   # Chennai Guindy
            (3.4, 14),  # Indore Vijay Nagar
            
            # Critical level (<2m)
            (1.8, 8),   # Ahmedabad Satellite
            
            # Inactive (keep current)
            # (1.5, 9) - Jaipur Malviya Nagar
        ]
        
        print("\n💧 Updating water levels for proper categorization...")
        
        for water_level, station_id in water_level_updates:
            cursor.execute("""
                UPDATE readings 
                SET water_level_m = %s 
                WHERE station_id = %s 
                AND date >= (SELECT MAX(date) FROM readings WHERE station_id = %s) - INTERVAL '7 days'
            """, (water_level, station_id, station_id))
            
            cursor.execute("SELECT name FROM stations WHERE id = %s", (station_id,))
            station_name = cursor.fetchone()[0]
            
            category = "Good" if water_level > 6 else "Moderate" if water_level > 4 else "Low" if water_level > 2 else "Critical"
            category_emoji = "🟢" if category == "Good" else "🟡" if category == "Moderate" else "🟠" if category == "Low" else "🔴"
            
            print(f"   {category_emoji} Station {station_id}: {station_name} - {water_level}m ({category})")
        
        conn.commit()
        cursor.close()
        
        print(f"\n✅ Updated station status and water levels successfully")
        return True
        
    except Exception as e:
        print(f"❌ Error updating stations: {e}")
        conn.rollback()
        return False

def verify_station_distribution(conn):
    """Verify the station distribution across categories"""
    try:
        cursor = conn.cursor()
        
        # Get station status count
        cursor.execute("SELECT status, COUNT(*) FROM stations GROUP BY status")
        status_counts = cursor.fetchall()
        
        # Get latest water levels for active stations
        cursor.execute("""
            SELECT s.id, s.name, s.status, r.water_level_m
            FROM stations s
            LEFT JOIN (
                SELECT DISTINCT ON (station_id) station_id, water_level_m
                FROM readings
                ORDER BY station_id, date DESC
            ) r ON s.id = r.station_id
            ORDER BY s.id
        """)
        
        stations_data = cursor.fetchall()
        
        print(f"\n📈 STATION DISTRIBUTION VERIFICATION:")
        
        for status, count in status_counts:
            print(f"🏢 {status.title()} Stations: {count}")
        
        print(f"\n📊 WATER LEVEL CATEGORIES:")
        
        categories = {'Good': 0, 'Moderate': 0, 'Low': 0, 'Critical': 0, 'Inactive': 0}
        
        for station_id, name, status, water_level in stations_data:
            if status == 'inactive':
                category = 'Inactive'
                emoji = "⚫"
            elif water_level and water_level > 6:
                category = 'Good'
                emoji = "🟢"
            elif water_level and water_level > 4:
                category = 'Moderate'
                emoji = "🟡"
            elif water_level and water_level > 2:
                category = 'Low'
                emoji = "🟠"
            else:
                category = 'Critical'
                emoji = "🔴"
            
            categories[category] += 1
            
            water_display = f"{water_level:.1f}m" if water_level else "N/A"
            print(f"   {emoji} Station {station_id}: {name} - {water_display} ({category})")
        
        print(f"\n🎯 CATEGORY SUMMARY:")
        for category, count in categories.items():
            if count > 0:
                emoji = "🟢" if category == "Good" else "🟡" if category == "Moderate" else "🟠" if category == "Low" else "🔴" if category == "Critical" else "⚫"
                print(f"   {emoji} {category}: {count} stations")
        
        cursor.close()
        return True
        
    except Exception as e:
        print(f"❌ Error verifying distribution: {e}")
        return False

def main():
    """Main update process"""
    print("🗺️  AquaVision - Station Status & Water Level Update")
    print("=" * 60)
    
    # Connect to database
    conn = connect_database()
    if not conn:
        return False
    
    try:
        # Step 1: Update station status and water levels
        if not update_station_status_and_levels(conn):
            return False
        
        # Step 2: Verify distribution
        if not verify_station_distribution(conn):
            print("⚠️  Updates completed with warnings")
        
        print(f"\n🚀 SUCCESS: Maps will now show proper station distribution!")
        print(f"📱 Restart the app to see the updated station status and colors")
        
        return True
        
    except Exception as e:
        print(f"❌ FATAL ERROR: {e}")
        return False
    
    finally:
        conn.close()

if __name__ == "__main__":
    success = main()
    
    if not success:
        print(f"\n💀 UPDATE FAILED")
    
    print(f"\n" + "=" * 60)