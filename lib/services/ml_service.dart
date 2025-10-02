import 'package:dio/dio.dart';

class MLService {
  static const String baseUrl = 'http://10.70.204.76:5001'; // ML service port
  static final Dio _dio = Dio();

  // Train ML models
  static Future<Map<String, dynamic>?> trainModels() async {
    try {
      final response = await _dio.post('$baseUrl/ml/train');
      
      if (response.statusCode == 200) {
        return response.data;
      }
      return null;
    } catch (e) {
      print('Error training models: $e');
      return null;
    }
  }

  // Predict water level
  static Future<Map<String, dynamic>?> predictWaterLevel({
    required double latitude,
    required double longitude,
    int? month,
    int? year,
    double? rainfall,
    double? soilPh,
    double? soilMoisture,
    double? temperature,
  }) async {
    try {
      final requestData = {
        'latitude': latitude,
        'longitude': longitude,
        'month': month ?? DateTime.now().month,
        'year': year ?? DateTime.now().year,
        'rainfall': rainfall ?? 1000,
        'soil_ph': soilPh ?? 7.0,
        'soil_moisture': soilMoisture ?? 25,
        'temperature': temperature ?? 25,
      };

      final response = await _dio.post(
        '$baseUrl/ml/predict',
        data: requestData,
      );

      if (response.statusCode == 200) {
        return response.data;
      }
      return null;
    } catch (e) {
      print('Error predicting water level: $e');
      return null;
    }
  }

  // Predict water level trend
  static Future<Map<String, dynamic>?> predictTrend({
    required double latitude,
    required double longitude,
    int monthsAhead = 6,
    double? rainfall,
    double? soilPh,
    double? soilMoisture,
    double? temperature,
  }) async {
    try {
      final requestData = {
        'latitude': latitude,
        'longitude': longitude,
        'months_ahead': monthsAhead,
        'rainfall': rainfall ?? 1000,
        'soil_ph': soilPh ?? 7.0,
        'soil_moisture': soilMoisture ?? 25,
        'temperature': temperature ?? 25,
      };

      final response = await _dio.post(
        '$baseUrl/ml/predict/trend',
        data: requestData,
      );

      if (response.statusCode == 200) {
        return response.data;
      }
      return null;
    } catch (e) {
      print('Error predicting trend: $e');
      return null;
    }
  }

  // Get model status
  static Future<Map<String, dynamic>?> getModelStatus() async {
    try {
      final response = await _dio.get('$baseUrl/ml/model/status');
      
      if (response.statusCode == 200) {
        return response.data;
      }
      return null;
    } catch (e) {
      print('Error getting model status: $e');
      return null;
    }
  }

  // Get feature importance
  static Future<Map<String, dynamic>?> getFeatureImportance() async {
    try {
      final response = await _dio.get('$baseUrl/ml/features/importance');
      
      if (response.statusCode == 200) {
        return response.data;
      }
      return null;
    } catch (e) {
      print('Error getting feature importance: $e');
      return null;
    }
  }

  // Enhanced prediction with weather data
  static Future<Map<String, dynamic>?> predictWithWeatherData({
    required double latitude,
    required double longitude,
    required Map<String, dynamic> weatherData,
  }) async {
    try {
      final requestData = {
        'latitude': latitude,
        'longitude': longitude,
        'month': DateTime.now().month,
        'year': DateTime.now().year,
        'rainfall': weatherData['rainfall'] ?? 1000,
        'temperature': weatherData['temperature'] ?? 25,
        'humidity': weatherData['humidity'] ?? 60,
        'soil_moisture': _calculateSoilMoisture(weatherData),
      };

      final response = await _dio.post(
        '$baseUrl/ml/predict',
        data: requestData,
      );

      if (response.statusCode == 200) {
        return response.data;
      }
      return null;
    } catch (e) {
      print('Error predicting with weather data: $e');
      return null;
    }
  }

  // Calculate soil moisture based on weather
  static double _calculateSoilMoisture(Map<String, dynamic> weatherData) {
    double baseMoisture = 25.0;
    double rainfall = weatherData['rainfall']?.toDouble() ?? 1000.0;
    double humidity = weatherData['humidity']?.toDouble() ?? 60.0;
    
    // Adjust based on rainfall and humidity
    double adjustment = (rainfall / 1000.0) * 10 + (humidity / 100.0) * 15;
    return (baseMoisture + adjustment).clamp(5.0, 45.0);
  }

  // Get seasonal prediction
  static Future<Map<String, dynamic>?> getSeasonalPrediction({
    required double latitude,
    required double longitude,
    required String season, // 'monsoon', 'summer', 'winter', 'post_monsoon'
  }) async {
    try {
      Map<String, dynamic> seasonalParams = _getSeasonalParameters(season);
      
      final requestData = {
        'latitude': latitude,
        'longitude': longitude,
        ...seasonalParams,
      };

      final response = await _dio.post(
        '$baseUrl/ml/predict',
        data: requestData,
      );

      if (response.statusCode == 200) {
        return response.data;
      }
      return null;
    } catch (e) {
      print('Error getting seasonal prediction: $e');
      return null;
    }
  }

  // Get seasonal parameters
  static Map<String, dynamic> _getSeasonalParameters(String season) {
    switch (season.toLowerCase()) {
      case 'monsoon':
        return {
          'month': 7,
          'rainfall': 1500,
          'soil_moisture': 35,
          'temperature': 28,
        };
      case 'summer':
        return {
          'month': 4,
          'rainfall': 300,
          'soil_moisture': 15,
          'temperature': 35,
        };
      case 'winter':
        return {
          'month': 1,
          'rainfall': 500,
          'soil_moisture': 20,
          'temperature': 20,
        };
      case 'post_monsoon':
        return {
          'month': 10,
          'rainfall': 800,
          'soil_moisture': 25,
          'temperature': 25,
        };
      default:
        return {
          'month': DateTime.now().month,
          'rainfall': 1000,
          'soil_moisture': 25,
          'temperature': 25,
        };
    }
  }
}