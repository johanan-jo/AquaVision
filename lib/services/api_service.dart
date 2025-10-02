import 'dart:convert';
import 'package:dio/dio.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:connectivity_plus/connectivity_plus.dart';
import '../models/station.dart';
import '../models/water_reading.dart';
import '../models/alert.dart';

class ApiService {
  static final ApiService _instance = ApiService._internal();
  factory ApiService() => _instance;
  ApiService._internal();

  final Dio _dio = Dio();

  static const String baseUrl = 'http://10.106.0.242:5000/api';
  
  // Cache keys
  static const String _stationsKey = 'cached_stations';
  static const String _readingsKey = 'cached_readings';
  static const String _alertsKey = 'cached_alerts';
  static const String _lastUpdateKey = 'last_update';

  Future<bool> _isOnline() async {
    final connectivityResult = await Connectivity().checkConnectivity();
    return connectivityResult != ConnectivityResult.none;
  }

  Future<void> _cacheData(String key, List<Map<String, dynamic>> data) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(key, jsonEncode(data));
    await prefs.setString(_lastUpdateKey, DateTime.now().toIso8601String());
  }

  Future<List<Map<String, dynamic>>?> _getCachedData(String key) async {
    final prefs = await SharedPreferences.getInstance();
    final cachedString = prefs.getString(key);
    if (cachedString != null) {
      return List<Map<String, dynamic>>.from(jsonDecode(cachedString));
    }
    return null;
  }

  Future<List<Station>> getStations() async {
    try {
      if (await _isOnline()) {
        // Make API call to backend
        final response = await _dio.get('$baseUrl/stations');
        if (response.statusCode == 200 && response.data['status'] == 'success') {
          final List<dynamic> stationsData = response.data['data'];
          final data = stationsData.map((item) => item as Map<String, dynamic>).toList();
          await _cacheData(_stationsKey, data);
          return data.map((json) => Station.fromJson(json)).toList();
        } else {
          throw Exception('API returned error: ${response.data}');
        }
      } else {
        // Load from cache when offline
        final cachedData = await _getCachedData(_stationsKey);
        if (cachedData != null) {
          return cachedData.map((json) => Station.fromJson(json)).toList();
        } else {
          throw Exception('No cached data available and device is offline');
        }
      }
    } catch (e) {
      print('Stations API Error: $e');
      // Try to load from cache as fallback
      final cachedData = await _getCachedData(_stationsKey);
      if (cachedData != null) {
        return cachedData.map((json) => Station.fromJson(json)).toList();
      } else {
        // Re-throw the error instead of trying to load mock data
        throw Exception('Failed to load stations: $e');
      }
    }
  }

  Future<List<WaterReading>> getReadings(String stationId) async {
    try {
      if (await _isOnline()) {
        // Make API call to backend for readings with extended date range for historical data
        final response = await _dio.get('$baseUrl/stations/$stationId/readings?days=1000&limit=100');
        if (response.statusCode == 200 && response.data['status'] == 'success') {
          final List<dynamic> readingsData = response.data['data'];
          final data = readingsData.map((item) => item as Map<String, dynamic>).toList();
          await _cacheData('${_readingsKey}_$stationId', data);
          return data.map((json) => WaterReading.fromJson(json)).toList();
        } else {
          throw Exception('API returned error: ${response.data}');
        }
      } else {
        final cachedData = await _getCachedData('${_readingsKey}_$stationId');
        if (cachedData != null) {
          return cachedData.map((json) => WaterReading.fromJson(json)).toList();
        } else {
          throw Exception('No cached data available and device is offline');
        }
      }
    } catch (e) {
      print('Readings API Error: $e');
      final cachedData = await _getCachedData('${_readingsKey}_$stationId');
      if (cachedData != null) {
        return cachedData.map((json) => WaterReading.fromJson(json)).toList();
      } else {
        // Return empty list instead of trying to load mock data
        return [];
      }
    }
  }

  Future<List<Alert>> getAlerts() async {
    try {
      if (await _isOnline()) {
        // Make API call to backend for alerts
        final response = await _dio.get('$baseUrl/alerts');
        if (response.statusCode == 200 && response.data['status'] == 'success') {
          final List<dynamic> alertsData = response.data['data'];
          final data = alertsData.map((item) => item as Map<String, dynamic>).toList();
          await _cacheData(_alertsKey, data);
          return data.map((json) => Alert.fromJson(json)).toList();
        } else {
          throw Exception('API returned error: ${response.data}');
        }
      } else {
        final cachedData = await _getCachedData(_alertsKey);
        if (cachedData != null) {
          return cachedData.map((json) => Alert.fromJson(json)).toList();
        } else {
          throw Exception('No cached data available and device is offline');
        }
      }
    } catch (e) {
      print('Alerts API Error: $e');
      final cachedData = await _getCachedData(_alertsKey);
      if (cachedData != null) {
        return cachedData.map((json) => Alert.fromJson(json)).toList();
      } else {
        // Return empty list instead of trying to load mock data
        return [];
      }
    }
  }

  Future<Map<String, dynamic>?> getAnalytics() async {
    try {
      if (await _isOnline()) {
        final response = await _dio.get('$baseUrl/analytics');
        if (response.statusCode == 200 && response.data['status'] == 'success') {
          return response.data['data'];
        } else {
          throw Exception('API returned error: ${response.data}');
        }
      }
      return null;
    } catch (e) {
      print('Analytics API Error: $e');
      return null;
    }
  }

  Future<DateTime?> getLastUpdateTime() async {
    final prefs = await SharedPreferences.getInstance();
    final lastUpdateString = prefs.getString(_lastUpdateKey);
    if (lastUpdateString != null) {
      return DateTime.parse(lastUpdateString);
    }
    return null;
  }

  Future<void> clearCache() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(_stationsKey);
    await prefs.remove(_readingsKey);
    await prefs.remove(_alertsKey);
    await prefs.remove(_lastUpdateKey);
  }
}