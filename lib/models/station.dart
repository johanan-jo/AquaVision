class Station {
  final int id;
  final String name;
  final String location;
  final double latitude;
  final double longitude;
  final String state;
  final String district;
  final String status;
  final DateTime createdAt;
  final double currentWaterLevel;
  final String quality;
  final DateTime lastUpdated;

  Station({
    required this.id,
    required this.name,
    required this.location,
    required this.latitude,
    required this.longitude,
    required this.state,
    required this.district,
    required this.status,
    required this.createdAt,
    required this.currentWaterLevel,
    required this.quality,
    required this.lastUpdated,
  });

  factory Station.fromJson(Map<String, dynamic> json) {
    final latestReading = json['latest_reading'] as Map<String, dynamic>?;
    
    return Station(
      id: json['id'],
      name: json['name'] ?? '',
      location: json['location'] ?? '',
      latitude: json['latitude'].toDouble(),
      longitude: json['longitude'].toDouble(),
      state: json['state'] ?? '',
      district: json['district'] ?? '',
      status: json['status'] ?? 'active',
      createdAt: DateTime.parse(json['created_at']),
      currentWaterLevel: latestReading?['water_level_m']?.toDouble() ?? 0.0,
      quality: latestReading?['quality'] ?? 'Unknown',
      lastUpdated: latestReading?['date'] != null 
          ? DateTime.parse(latestReading!['date'])
          : DateTime.now(),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'location': location,
      'latitude': latitude,
      'longitude': longitude,
      'state': state,
      'district': district,
      'status': status,
      'created_at': createdAt.toIso8601String(),
      'latest_reading': {
        'water_level_m': currentWaterLevel,
        'quality': quality,
        'date': lastUpdated.toIso8601String(),
      },
    };
  }
}