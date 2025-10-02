#!/usr/bin/env python3
"""
Test script for the new API endpoints
"""
import requests

BASE_URL = 'http://localhost:5000'

def test_station_readings():
    """Test the new station readings endpoint"""
    print("\n🧪 Testing Station Readings Endpoint...")
    
    # Test reading endpoint for station 13 (first station from real data)
    # Use a large days parameter to get historical data from 2023
    response = requests.get(f'{BASE_URL}/api/stations/13/readings?days=1000')
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Station 13 Readings: {data['status']} - {data['message']}")
        print(f"   Found {data['count']} readings")
        if data['data']:
            print(f"   Latest reading date: {data['data'][0]['date']}")
    else:
        print(f"❌ Station Readings Error: {response.status_code}")
        print(f"   Response: {response.text}")

def test_analytics():
    """Test the new analytics endpoint"""
    print("\n📊 Testing Analytics Endpoint...")
    
    response = requests.get(f'{BASE_URL}/api/analytics')
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Analytics: {data['status']}")
        overview = data['data']['overview']
        print(f"   Total Stations: {overview['total_stations']}")
        print(f"   Active Stations: {overview['active_stations']}")
        print(f"   Total Readings: {overview['total_readings']}")
        print(f"   Total Alerts: {overview['total_alerts']}")
        print(f"   Unread Alerts: {overview['unread_alerts']}")
        
        if 'water_levels' in data['data']:
            water = data['data']['water_levels']
            print(f"   Avg Water Level: {water['average']} {water['unit']}")
        
        if 'temperature' in data['data']:
            temp = data['data']['temperature']
            print(f"   Avg Temperature: {temp['average']} {temp['unit']}")
            
    else:
        print(f"❌ Analytics Error: {response.status_code}")
        print(f"   Response: {response.text}")

def main():
    print("🔍 Testing New API Endpoints...")
    print("=" * 50)
    
    test_station_readings()
    test_analytics()
    
    print("\n" + "=" * 50)
    print("🏁 New Endpoint Testing Complete!")

if __name__ == "__main__":
    main()