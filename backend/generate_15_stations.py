#!/usr/bin/env python3
"""
Generate 15 realistic groundwater monitoring stations across India
with variations based on the original DWLR dataset
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

# Define 15 stations across India with realistic geographic and climatic characteristics
STATIONS_DATA = [
    {
        'id': 1, 'name': 'Delhi Central', 'district': 'Central Delhi', 'state': 'Delhi',
        'latitude': 28.6139, 'longitude': 77.2090,
        'climate_type': 'semi-arid', 'region': 'north',
        'water_level_offset': 0.0, 'temp_offset': 0.0, 'rainfall_multiplier': 1.0,
        'ph_offset': 0.0, 'do_offset': 0.0
    },
    {
        'id': 2, 'name': 'Mumbai Andheri', 'district': 'Mumbai Suburban', 'state': 'Maharashtra',
        'latitude': 19.1136, 'longitude': 72.8697,
        'climate_type': 'tropical', 'region': 'west',
        'water_level_offset': -1.5, 'temp_offset': 3.0, 'rainfall_multiplier': 2.8,
        'ph_offset': 0.2, 'do_offset': -0.5
    },
    {
        'id': 3, 'name': 'Bangalore Electronic City', 'district': 'Bangalore Urban', 'state': 'Karnataka',
        'latitude': 12.9716, 'longitude': 77.5946,
        'climate_type': 'tropical_savanna', 'region': 'south',
        'water_level_offset': -0.8, 'temp_offset': -2.0, 'rainfall_multiplier': 1.4,
        'ph_offset': -0.1, 'do_offset': 0.3
    },
    {
        'id': 4, 'name': 'Chennai Guindy', 'district': 'Chennai', 'state': 'Tamil Nadu',
        'latitude': 13.0827, 'longitude': 80.2707,
        'climate_type': 'tropical_wet_dry', 'region': 'south',
        'water_level_offset': -2.0, 'temp_offset': 4.0, 'rainfall_multiplier': 1.2,
        'ph_offset': 0.3, 'do_offset': -0.8
    },
    {
        'id': 5, 'name': 'Kolkata Salt Lake', 'district': 'North 24 Parganas', 'state': 'West Bengal',
        'latitude': 22.5726, 'longitude': 88.3639,
        'climate_type': 'tropical_wet', 'region': 'east',
        'water_level_offset': 1.2, 'temp_offset': 1.5, 'rainfall_multiplier': 2.2,
        'ph_offset': -0.2, 'do_offset': 0.6
    },
    {
        'id': 6, 'name': 'Hyderabad Gachibowli', 'district': 'Rangareddy', 'state': 'Telangana',
        'latitude': 17.3850, 'longitude': 78.4867,
        'climate_type': 'tropical_dry', 'region': 'south',
        'water_level_offset': -1.2, 'temp_offset': 2.5, 'rainfall_multiplier': 0.8,
        'ph_offset': 0.1, 'do_offset': -0.3
    },
    {
        'id': 7, 'name': 'Pune Hinjewadi', 'district': 'Pune', 'state': 'Maharashtra',
        'latitude': 18.5204, 'longitude': 73.8567,
        'climate_type': 'tropical_wet_dry', 'region': 'west',
        'water_level_offset': -0.9, 'temp_offset': 1.0, 'rainfall_multiplier': 1.6,
        'ph_offset': 0.0, 'do_offset': 0.2
    },
    {
        'id': 8, 'name': 'Ahmedabad Satellite', 'district': 'Ahmedabad', 'state': 'Gujarat',
        'latitude': 23.0225, 'longitude': 72.5714,
        'climate_type': 'arid', 'region': 'west',
        'water_level_offset': -2.5, 'temp_offset': 3.5, 'rainfall_multiplier': 0.6,
        'ph_offset': 0.4, 'do_offset': -1.0
    },
    {
        'id': 9, 'name': 'Jaipur Malviya Nagar', 'district': 'Jaipur', 'state': 'Rajasthan',
        'latitude': 26.9124, 'longitude': 75.7873,
        'climate_type': 'arid', 'region': 'north',
        'water_level_offset': -3.0, 'temp_offset': 2.0, 'rainfall_multiplier': 0.4,
        'ph_offset': 0.5, 'do_offset': -1.2
    },
    {
        'id': 10, 'name': 'Lucknow Gomti Nagar', 'district': 'Lucknow', 'state': 'Uttar Pradesh',
        'latitude': 26.8467, 'longitude': 80.9462,
        'climate_type': 'humid_subtropical', 'region': 'north',
        'water_level_offset': 0.5, 'temp_offset': -1.0, 'rainfall_multiplier': 1.3,
        'ph_offset': -0.1, 'do_offset': 0.4
    },
    {
        'id': 11, 'name': 'Bhubaneswar Patia', 'district': 'Khordha', 'state': 'Odisha',
        'latitude': 20.2961, 'longitude': 85.8245,
        'climate_type': 'tropical_wet', 'region': 'east',
        'water_level_offset': 0.8, 'temp_offset': 2.0, 'rainfall_multiplier': 2.0,
        'ph_offset': -0.3, 'do_offset': 0.7
    },
    {
        'id': 12, 'name': 'Kochi Kakkanad', 'district': 'Ernakulam', 'state': 'Kerala',
        'latitude': 9.9312, 'longitude': 76.2673,
        'climate_type': 'tropical_monsoon', 'region': 'south',
        'water_level_offset': 2.0, 'temp_offset': 0.5, 'rainfall_multiplier': 3.5,
        'ph_offset': -0.4, 'do_offset': 1.0
    },
    {
        'id': 13, 'name': 'Chandigarh Sector 34', 'district': 'Chandigarh', 'state': 'Chandigarh',
        'latitude': 30.7333, 'longitude': 76.7794,
        'climate_type': 'humid_subtropical', 'region': 'north',
        'water_level_offset': -0.3, 'temp_offset': -1.5, 'rainfall_multiplier': 1.1,
        'ph_offset': 0.0, 'do_offset': 0.1
    },
    {
        'id': 14, 'name': 'Indore Vijay Nagar', 'district': 'Indore', 'state': 'Madhya Pradesh',
        'latitude': 22.7196, 'longitude': 75.8577,
        'climate_type': 'tropical_dry', 'region': 'central',
        'water_level_offset': -1.5, 'temp_offset': 1.5, 'rainfall_multiplier': 0.9,
        'ph_offset': 0.2, 'do_offset': -0.2
    },
    {
        'id': 15, 'name': 'Coimbatore Peelamedu', 'district': 'Coimbatore', 'state': 'Tamil Nadu',
        'latitude': 11.0168, 'longitude': 76.9558,
        'climate_type': 'tropical_wet_dry', 'region': 'south',
        'water_level_offset': -1.0, 'temp_offset': 1.0, 'rainfall_multiplier': 1.5,
        'ph_offset': 0.1, 'do_offset': 0.0
    }
]

def load_original_data():
    """Load the original DWLR dataset"""
    csv_path = 'data/DWLR_Dataset_2023.csv'
    if not os.path.exists(csv_path):
        print(f"❌ Error: {csv_path} not found!")
        print("Please ensure DWLR_Dataset_2023.csv is in the backend/data directory")
        return None
    
    df = pd.read_csv(csv_path)
    print(f"✅ Loaded original dataset: {len(df)} records")
    print(f"📊 Columns: {list(df.columns)}")
    return df

def apply_regional_variations(df, station):
    """Apply realistic variations based on station characteristics"""
    df_varied = df.copy()
    
    # Add random noise for natural variation
    np.random.seed(station['id'])  # Consistent randomness per station
    
    # Water level variations (geographic and seasonal)
    water_level_noise = np.random.normal(0, 0.1, len(df))
    df_varied['Water_Level_m'] = df['Water_Level_m'] + station['water_level_offset'] + water_level_noise
    
    # Temperature variations (climate-based)
    temp_noise = np.random.normal(0, 0.5, len(df))
    df_varied['Temperature_C'] = df['Temperature_C'] + station['temp_offset'] + temp_noise
    
    # Rainfall variations (regional climate)
    rainfall_noise = np.random.normal(1, 0.1, len(df))
    df_varied['Rainfall_mm'] = df['Rainfall_mm'] * station['rainfall_multiplier'] * rainfall_noise
    df_varied['Rainfall_mm'] = np.maximum(df_varied['Rainfall_mm'], 0)  # No negative rainfall
    
    # pH variations (geological differences)
    ph_noise = np.random.normal(0, 0.05, len(df))
    df_varied['pH'] = df['pH'] + station['ph_offset'] + ph_noise
    df_varied['pH'] = np.clip(df_varied['pH'], 6.0, 9.0)  # Realistic pH range
    
    # Dissolved Oxygen variations (regional water quality)
    do_noise = np.random.normal(0, 0.1, len(df))
    df_varied['Dissolved_Oxygen_mg_L'] = df['Dissolved_Oxygen_mg_L'] + station['do_offset'] + do_noise
    df_varied['Dissolved_Oxygen_mg_L'] = np.maximum(df_varied['Dissolved_Oxygen_mg_L'], 0.1)  # Minimum DO
    
    # Round to realistic precision
    df_varied['Water_Level_m'] = df_varied['Water_Level_m'].round(2)
    df_varied['Temperature_C'] = df_varied['Temperature_C'].round(1)
    df_varied['Rainfall_mm'] = df_varied['Rainfall_mm'].round(1)
    df_varied['pH'] = df_varied['pH'].round(2)
    df_varied['Dissolved_Oxygen_mg_L'] = df_varied['Dissolved_Oxygen_mg_L'].round(2)
    
    return df_varied

def generate_station_datasets():
    """Generate datasets for all 15 stations"""
    # Load original data
    original_df = load_original_data()
    if original_df is None:
        return False
    
    print(f"\n🏭 Generating data for {len(STATIONS_DATA)} stations...")
    
    # Create stations data
    stations_list = []
    all_readings = []
    
    for station in STATIONS_DATA:
        print(f"📍 Processing Station {station['id']}: {station['name']}")
        
        # Add station info
        stations_list.append({
            'id': station['id'],
            'name': station['name'],
            'district': station['district'],
            'state': station['state'],
            'latitude': station['latitude'],
            'longitude': station['longitude'],
            'climate_type': station['climate_type'],
            'region': station['region']
        })
        
        # Generate varied readings for this station
        varied_df = apply_regional_variations(original_df, station)
        
        # Add station_id to readings
        varied_df['station_id'] = station['id']
        
        # Collect all readings
        all_readings.append(varied_df)
        
        print(f"   ✅ Generated {len(varied_df)} readings")
        print(f"   📊 Water Level Range: {varied_df['Water_Level_m'].min():.2f} - {varied_df['Water_Level_m'].max():.2f}m")
        print(f"   🌡️  Temperature Range: {varied_df['Temperature_C'].min():.1f} - {varied_df['Temperature_C'].max():.1f}°C")
    
    # Combine all readings
    combined_readings = pd.concat(all_readings, ignore_index=True)
    
    # Save stations data
    stations_df = pd.DataFrame(stations_list)
    stations_df.to_csv('stations_15.csv', index=False)
    print(f"\n💾 Saved stations data: stations_15.csv ({len(stations_df)} stations)")
    
    # Save readings data
    combined_readings.to_csv('readings_15_stations.csv', index=False)
    print(f"💾 Saved readings data: readings_15_stations.csv ({len(combined_readings)} readings)")
    
    # Generate summary statistics
    print(f"\n📈 SUMMARY STATISTICS:")
    print(f"🏢 Total Stations: {len(stations_df)}")
    print(f"📊 Total Readings: {len(combined_readings)}")
    print(f"📅 Records per Station: {len(combined_readings) // len(stations_df)}")
    
    print(f"\n🌍 GEOGRAPHIC DISTRIBUTION:")
    for region in ['north', 'south', 'east', 'west', 'central']:
        count = len([s for s in STATIONS_DATA if s['region'] == region])
        if count > 0:
            print(f"   {region.title()}: {count} stations")
    
    print(f"\n🌦️  CLIMATE DISTRIBUTION:")
    climate_types = [s['climate_type'] for s in STATIONS_DATA]
    for climate in set(climate_types):
        count = climate_types.count(climate)
        print(f"   {climate.replace('_', ' ').title()}: {count} stations")
    
    return True

if __name__ == "__main__":
    print("🌊 AquaVision - 15 Station Data Generator")
    print("=" * 50)
    
    success = generate_station_datasets()
    
    if success:
        print(f"\n✅ SUCCESS: Generated 15 stations with varied DWLR data!")
        print(f"📂 Files created:")
        print(f"   - stations_15.csv (station metadata)")
        print(f"   - readings_15_stations.csv (all readings)")
        print(f"\n🚀 Next steps:")
        print(f"   1. Run import_15_stations.py to update database")
        print(f"   2. Update Flutter app for 15 stations")
        print(f"   3. Test the expanded monitoring system")
    else:
        print(f"\n❌ FAILED: Could not generate station data")