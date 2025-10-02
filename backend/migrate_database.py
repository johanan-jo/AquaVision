#!/usr/bin/env python3
"""
Add status column to stations table and update data
"""

import psycopg2
from datetime import datetime, timedelta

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

def add_status_column(conn):
    """Add status column to stations table"""
    try:
        cursor = conn.cursor()
        
        print("🔧 Adding status column to stations table...")
        
        # Check if status column already exists
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='stations' AND column_name='status'
        """)
        
        if cursor.fetchone():
            print("   ℹ️  Status column already exists")
        else:
            # Add status column
            cursor.execute("""
                ALTER TABLE stations 
                ADD COLUMN status VARCHAR(20) DEFAULT 'active' NOT NULL
            """)
            print("   ✅ Status column added successfully")
        
        conn.commit()
        cursor.close()
        return True
        
    except Exception as e:
        print(f"❌ Error adding status column: {e}")
        conn.rollback()
        return False

def update_station_status(conn):
    """Update station status - make some active"""
    try:
        cursor = conn.cursor()
        
        # Define which stations should be active (stations with good water levels)
        active_stations = [1, 5, 10, 12, 13]  # Delhi, Kolkata, Lucknow, Kochi, Chandigarh
        
        print("🔄 Updating station status...")
        
        # First, set all stations to inactive
        cursor.execute("UPDATE stations SET status = 'inactive'")
        
        # Then set specific stations to active
        for station_id in active_stations:
            cursor.execute("""
                UPDATE stations 
                SET status = 'active' 
                WHERE id = %s
            """, (station_id,))
            
            cursor.execute("SELECT name FROM stations WHERE id = %s", (station_id,))
            station_name = cursor.fetchone()[0]
            print(f"   ✅ Station {station_id}: {station_name} - ACTIVE")
        
        conn.commit()
        cursor.close()
        
        print(f"✅ Updated {len(active_stations)} stations to active status")
        return True
        
    except Exception as e:
        print(f"❌ Error updating station status: {e}")
        conn.rollback()
        return False

def add_alerts(conn):
    """Add sample alerts for different stations"""
    try:
        cursor = conn.cursor()
        
        # Clear existing alerts
        cursor.execute("DELETE FROM alerts")
        
        # Define alert types and messages
        alerts_data = [
            {
                'station_id': 9,  # Jaipur - low water level
                'type': 'water_level',
                'severity': 'critical',
                'title': 'Critical Water Level',
                'message': 'Water level below 2m threshold. Immediate attention required.',
                'is_active': True,
                'created_days_ago': 1
            },
            {
                'station_id': 4,  # Chennai - water quality
                'type': 'quality',
                'severity': 'warning',
                'title': 'Water Quality Alert',
                'message': 'pH levels outside normal range. Monitor water quality parameters.',
                'is_active': True,
                'created_days_ago': 2
            },
            {
                'station_id': 8,  # Ahmedabad - maintenance
                'type': 'maintenance',
                'severity': 'info',
                'title': 'Scheduled Maintenance',
                'message': 'Routine equipment maintenance scheduled for tomorrow 10:00 AM.',
                'is_active': True,
                'created_days_ago': 0
            },
            {
                'station_id': 2,  # Mumbai - high rainfall
                'type': 'weather',
                'severity': 'warning',
                'title': 'Heavy Rainfall Alert',
                'message': 'Monsoon activity detected. Water levels may rise rapidly.',
                'is_active': True,
                'created_days_ago': 0
            },
            {
                'station_id': 14,  # Indore - sensor issue
                'type': 'equipment',
                'severity': 'warning',
                'title': 'Sensor Malfunction',
                'message': 'Temperature sensor showing irregular readings. Technical team notified.',
                'is_active': True,
                'created_days_ago': 3
            },
            {
                'station_id': 1,  # Delhi - resolved issue
                'type': 'system',
                'severity': 'info',
                'title': 'System Update Complete',
                'message': 'Software update applied successfully. All systems operational.',
                'is_active': False,
                'created_days_ago': 5
            },
            {
                'station_id': 12,  # Kochi - good status
                'type': 'status',
                'severity': 'info',
                'title': 'Optimal Performance',
                'message': 'All parameters within normal range. Station operating efficiently.',
                'is_active': True,
                'created_days_ago': 1
            },
            {
                'station_id': 6,  # Hyderabad - data anomaly
                'type': 'data',
                'severity': 'warning',
                'title': 'Data Anomaly Detected',
                'message': 'Unusual pattern in dissolved oxygen readings. Investigating cause.',
                'is_active': True,
                'created_days_ago': 2
            }
        ]
        
        print("📢 Adding alerts...")
        
        for alert in alerts_data:
            # Calculate the created_at timestamp
            created_at = datetime.now() - timedelta(days=alert['created_days_ago'])
            
            insert_query = """
            INSERT INTO alerts (station_id, alert_type, severity, title, message, is_active, triggered_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            
            cursor.execute(insert_query, (
                alert['station_id'],
                alert['type'],
                alert['severity'],
                alert['title'],
                alert['message'],
                alert['is_active'],
                created_at
            ))
            
            # Get station name for logging
            cursor.execute("SELECT name FROM stations WHERE id = %s", (alert['station_id'],))
            station_name = cursor.fetchone()[0]
            
            status = "ACTIVE" if alert['is_active'] else "RESOLVED"
            print(f"   📢 {alert['severity'].upper()}: {station_name} - {alert['title']} ({status})")
        
        conn.commit()
        cursor.close()
        
        print(f"✅ Added {len(alerts_data)} alerts to the system")
        return True
        
    except Exception as e:
        print(f"❌ Error adding alerts: {e}")
        conn.rollback()
        return False

def main():
    """Main migration and update process"""
    print("🔧 AquaVision - Database Migration & Updates")
    print("=" * 50)
    
    # Connect to database
    conn = connect_database()
    if not conn:
        return False
    
    try:
        # Step 1: Add status column
        if not add_status_column(conn):
            return False
        
        # Step 2: Update station status
        if not update_station_status(conn):
            return False
        
        # Step 3: Add alerts
        if not add_alerts(conn):
            return False
        
        print(f"\n🚀 SUCCESS: Database updated successfully!")
        print(f"📱 Ready for enhanced app functionality")
        
        return True
        
    except Exception as e:
        print(f"❌ FATAL ERROR: {e}")
        return False
    
    finally:
        conn.close()

if __name__ == "__main__":
    success = main()
    
    if not success:
        print(f"\n💀 MIGRATION FAILED")
    
    print(f"\n" + "=" * 50)