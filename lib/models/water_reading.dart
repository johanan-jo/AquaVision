class WaterReading {
  final int id;
  final int stationId;
  final String? stationName;
  final DateTime date;
  final double waterLevel;
  final double temperature;
  final double rainfall;
  final double ph;
  final double dissolvedOxygen;
  final double depth;
  final String quality;

  WaterReading({
    required this.id,
    required this.stationId,
    this.stationName,
    required this.date,
    required this.waterLevel,
    required this.temperature,
    required this.rainfall,
    required this.ph,
    required this.dissolvedOxygen,
    required this.depth,
    required this.quality,
  });

  // For backward compatibility
  DateTime get timestamp => date;

  factory WaterReading.fromJson(Map<String, dynamic> json) {
    return WaterReading(
      id: json['id'],
      stationId: json['station_id'],
      stationName: json['station_name'],
      date: DateTime.parse(json['date']),
      waterLevel: json['water_level_m'].toDouble(),
      temperature: json['temperature_c'].toDouble(),
      rainfall: json['rainfall_mm'].toDouble(),
      ph: json['ph'].toDouble(),
      dissolvedOxygen: json['dissolved_oxygen_mg_l'].toDouble(),
      depth: json['depth_m'].toDouble(),
      quality: json['quality'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'station_id': stationId,
      'station_name': stationName,
      'date': date.toIso8601String(),
      'water_level_m': waterLevel,
      'temperature_c': temperature,
      'rainfall_mm': rainfall,
      'ph': ph,
      'dissolved_oxygen_mg_l': dissolvedOxygen,
      'depth_m': depth,
      'quality': quality,
    };
  }
}