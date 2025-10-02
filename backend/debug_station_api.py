#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models import db, Station

def debug_station_api():
    app = create_app()
    with app.app_context():
        print("🔍 Debug Station API Response:")
        print("=" * 50)
        
        # Get first 3 stations and their raw data
        stations = Station.query.limit(3).all()
        
        for station in stations:
            print(f"\n📍 Station {station.id}: {station.name}")
            print(f"   Raw status attribute: {station.status}")
            print(f"   Raw status type: {type(station.status)}")
            
            # Test the to_dict method
            station_dict = station.to_dict()
            print(f"   to_dict() status: {station_dict.get('status', 'MISSING')}")
            print(f"   to_dict() keys: {list(station_dict.keys())}")

if __name__ == "__main__":
    debug_station_api()