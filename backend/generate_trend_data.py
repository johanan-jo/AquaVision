#!/usr/bin/env python3
"""
Generate dummy historical readings for all 15 stations to show water level trends
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models import db, Station, Reading
from datetime import datetime, timedelta
import random
import numpy as np

def generate_trend_readings():
    """Generate realistic trend data for all stations"""
    app = create_app()
    with app.app_context():
        print("🌊 AquaVision - Generating Water Level Trend Data")
        print("=" * 60)
        
        # Get all stations
        stations = Station.query.all()
        print(f"📍 Found {len(stations)} stations")
        
        # Clear existing readings first
        existing_count = Reading.query.count()
        print(f"🗑️  Clearing {existing_count} existing readings...")
        Reading.query.delete()
        db.session.commit()
        
        total_readings = 0
        
        for station in stations:
            print(f"\n📊 Generating trend data for: {station.name}")
            
            # Station-specific parameters for realistic trends
            base_level = {
                1: 6.5,   # Delhi Central - Good
                2: 3.1,   # Mumbai Andheri - Low
                3: 4.8,   # Bangalore Electronic City - Moderate
                4: 2.8,   # Chennai Guindy - Low
                5: 6.2,   # Kolkata Salt Lake - Good
                6: 4.5,   # Hyderabad Gachibowli - Moderate
                7: 4.9,   # Pune Hinjewadi - Moderate
                8: 1.8,   # Ahmedabad Satellite - Critical
                9: 1.53,  # Jaipur Malviya Nagar - Inactive
                10: 6.1,  # Lucknow Gomti Nagar - Good
                11: 5.2,  # Bhubaneswar Patia - Moderate
                12: 6.8,  # Kochi Kakkanad - Good
                13: 6.3,  # Chandigarh Sector 34 - Good
                14: 3.4,  # Indore Vijay Nagar - Low
                15: 4.6   # Coimbatore Peelamedu - Moderate
            }.get(station.id, 4.0)
            
            # Generate 30 days of historical data
            readings_generated = 0
            for days_ago in range(30, 0, -1):  # 30 days ago to yesterday
                reading_date = datetime.utcnow() - timedelta(days=days_ago)
                
                # Create seasonal and random variations
                # Simulate monsoon effect (higher levels in monsoon months)
                month = reading_date.month
                monsoon_factor = 1.0
                if month in [6, 7, 8, 9]:  # Monsoon months
                    monsoon_factor = 1.2
                elif month in [3, 4, 5]:  # Pre-monsoon (lower levels)
                    monsoon_factor = 0.8
                
                # Add gradual trend (slight decline over time for realism)
                trend_factor = 1.0 - (days_ago * 0.002)  # 0.2% decline per day
                
                # Random daily variation
                daily_variation = random.uniform(0.85, 1.15)
                
                # Calculate final water level
                water_level = base_level * monsoon_factor * trend_factor * daily_variation
                water_level = max(0.1, water_level)  # Minimum 0.1m
                
                # Generate other realistic parameters
                temperature = random.uniform(20, 35)  # Celsius
                rainfall = 0
                if month in [6, 7, 8, 9]:  # Monsoon rainfall
                    rainfall = random.uniform(0, 50)
                elif random.random() < 0.1:  # 10% chance of rain in other months
                    rainfall = random.uniform(0, 10)
                
                ph = random.uniform(6.5, 8.5)
                dissolved_oxygen = random.uniform(4, 12)
                depth = water_level + random.uniform(10, 50)  # Well depth
                
                # Quality assessment
                if water_level > 5:
                    quality = "Good"
                elif water_level > 3:
                    quality = "Moderate"
                elif water_level > 1.5:
                    quality = "Poor"
                else:
                    quality = "Critical"
                
                # Create reading
                reading = Reading(
                    station_id=station.id,
                    date=reading_date,
                    water_level_m=round(water_level, 2),
                    temperature_c=round(temperature, 1),
                    rainfall_mm=round(rainfall, 1),
                    ph=round(ph, 2),
                    dissolved_oxygen_mg_l=round(dissolved_oxygen, 2),
                    depth_m=round(depth, 2),
                    quality=quality
                )
                
                db.session.add(reading)
                readings_generated += 1
            
            print(f"   ✅ Generated {readings_generated} readings")
            print(f"   📊 Base level: {base_level}m")
            
            total_readings += readings_generated
        
        # Commit all changes
        db.session.commit()
        
        print(f"\n🎯 SUMMARY:")
        print(f"📊 Total readings generated: {total_readings}")
        print(f"🏢 Stations with trend data: {len(stations)}")
        print(f"📅 Historical range: 30 days")
        print(f"🔄 Data points per station: ~30")
        
        print(f"\n✅ SUCCESS: Water level trends are now available!")
        print(f"📱 The mobile app charts will now show proper trend data")
        
        return True

if __name__ == "__main__":
    try:
        success = generate_trend_readings()
        if success:
            print(f"\n🚀 Ready to test: Restart the mobile app to see trend charts!")
        else:
            print(f"\n❌ Failed to generate trend data")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")