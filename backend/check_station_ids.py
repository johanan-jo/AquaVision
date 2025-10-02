#!/usr/bin/env python3
"""
Check what station IDs exist in the database
"""
import requests

def check_station_ids():
    """Check available station IDs"""
    
    print("🔍 Checking Available Station IDs")
    print("=" * 50)
    
    try:
        response = requests.get("http://10.249.21.76:5000/api/stations")
        if response.status_code == 200:
            data = response.json()
            stations = data['data']
            
            print(f"Found {len(stations)} stations:")
            for station in stations:
                print(f"  ID: {station['id']}, Name: {station['name']}")
                
            # Test readings for the first station
            if stations:
                first_station_id = stations[0]['id']
                print(f"\nTesting readings for station ID {first_station_id}:")
                
                readings_response = requests.get(f"http://10.249.21.76:5000/api/stations/{first_station_id}/readings?days=30&limit=10")
                print(f"Readings API Status: {readings_response.status_code}")
                
                if readings_response.status_code == 200:
                    readings_data = readings_response.json()
                    print(f"✅ SUCCESS - Found {len(readings_data['data'])} readings")
                else:
                    print(f"❌ FAILED - {readings_response.text}")
        else:
            print(f"Failed to get stations: {response.text}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_station_ids()