#!/usr/bin/env python3
"""
Update stations to be active and add alerts to the database
"""

import psycopg2
from datetime import datetime, timedelta
import random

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
            INSERT INTO alerts (station_id, type, severity, title, message, is_active, created_at)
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

def verify_updates(conn):
    """Verify the updates were applied correctly"""
    try:
        cursor = conn.cursor()
        
        # Check active stations
        cursor.execute("SELECT COUNT(*) FROM stations WHERE status = 'active'")
        active_count = cursor.fetchone()[0]
        
        # Check alerts
        cursor.execute("SELECT COUNT(*) FROM alerts WHERE is_active = true")
        active_alerts = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM alerts")
        total_alerts = cursor.fetchone()[0]
        
        # Get station details
        cursor.execute("""
            SELECT id, name, status 
            FROM stations 
            WHERE status = 'active' 
            ORDER BY id
        """)
        active_stations = cursor.fetchall()
        
        print(f"\n📈 VERIFICATION RESULTS:")
        print(f"🏢 Active Stations: {active_count}")
        print(f"📢 Total Alerts: {total_alerts}")
        print(f"⚠️  Active Alerts: {active_alerts}")
        
        print(f"\n🟢 ACTIVE STATIONS:")
        for station_id, name, status in active_stations:
            print(f"   Station {station_id}: {name}")
        
        # Show sample alerts
        cursor.execute("""
            SELECT s.name, a.severity, a.title, a.is_active
            FROM alerts a
            JOIN stations s ON a.station_id = s.id
            WHERE a.is_active = true
            ORDER BY a.created_at DESC
            LIMIT 5
        """)
        sample_alerts = cursor.fetchall()
        
        print(f"\n📢 RECENT ACTIVE ALERTS:")
        for station_name, severity, title, is_active in sample_alerts:
            print(f"   {severity.upper()}: {station_name} - {title}")
        
        cursor.close()
        return True
        
    except Exception as e:
        print(f"❌ Error verifying updates: {e}")
        return False

def main():
    """Main update process"""
    print("🔧 AquaVision - Station Status & Alerts Update")
    print("=" * 55)
    
    # Connect to database
    conn = connect_database()
    if not conn:
        return False
    
    try:
        # Step 1: Update station status
        if not update_station_status(conn):
            return False
        
        # Step 2: Add alerts
        if not add_alerts(conn):
            return False
        
        # Step 3: Verify updates
        if not verify_updates(conn):
            print("⚠️  Updates completed with warnings")
        
        print(f"\n🚀 SUCCESS: Station status and alerts updated!")
        print(f"📱 Next: Update Flutter app for enhanced functionality")
        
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
        print(f"🔧 Check database connection and try again")
    
    print(f"\n" + "=" * 55)