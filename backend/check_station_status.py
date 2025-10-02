#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models import db, Station
from sqlalchemy import text

def check_station_status():
    app = create_app()
    with app.app_context():
        print("🔍 Station Status in Database:")
        print("=" * 50)
        
        # Query all stations
        stations = Station.query.order_by(Station.id).all()
        
        active_count = 0
        inactive_count = 0
        
        for station in stations:
            status_emoji = "🟢" if station.status == "active" else "⚫"
            print(f"{status_emoji} Station {station.id}: {station.name} - {station.status.upper()}")
            
            if station.status == "active":
                active_count += 1
            else:
                inactive_count += 1
        
        print("\n📊 Summary:")
        print(f"Active Stations: {active_count}")
        print(f"Inactive Stations: {inactive_count}")
        print(f"Total Stations: {active_count + inactive_count}")

if __name__ == "__main__":
    check_station_status()