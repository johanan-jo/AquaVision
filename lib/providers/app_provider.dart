import 'package:flutter/material.dart';
import '../services/api_service.dart';
import '../models/station.dart';
import '../models/water_reading.dart';
import '../models/alert.dart';

class AppProvider with ChangeNotifier {
  final ApiService _apiService = ApiService();
  
  List<Station> _stations = [];
  List<WaterReading> _readings = [];
  List<Alert> _alerts = [];
  bool _isLoading = false;
  String? _error;
  DateTime? _lastUpdate;

  List<Station> get stations => _stations;
  List<WaterReading> get readings => _readings;
  List<Alert> get alerts => _alerts;
  bool get isLoading => _isLoading;
  String? get error => _error;
  DateTime? get lastUpdate => _lastUpdate;

  List<Alert> get unreadAlerts => _alerts.where((alert) => !alert.isRead).toList();
  int get unreadAlertsCount => unreadAlerts.length;

  Future<void> loadStations() async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      _stations = await _apiService.getStations();
      _lastUpdate = await _apiService.getLastUpdateTime();
    } catch (e) {
      _error = 'Failed to load stations: $e';
    }

    _isLoading = false;
    notifyListeners();
  }

  Future<void> loadReadings(int stationId) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      _readings = await _apiService.getReadings(stationId.toString());
    } catch (e) {
      _error = 'Failed to load readings: $e';
    }

    _isLoading = false;
    notifyListeners();
  }

  Future<void> loadAlerts() async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      _alerts = await _apiService.getAlerts();
    } catch (e) {
      _error = 'Failed to load alerts: $e';
    }

    _isLoading = false;
    notifyListeners();
  }

  Future<void> refreshData() async {
    await Future.wait([
      loadStations(),
      loadAlerts(),
    ]);
  }

  void markAlertAsRead(int alertId) {
    final alertIndex = _alerts.indexWhere((alert) => alert.id == alertId);
    if (alertIndex != -1) {
      _alerts[alertIndex] = Alert(
        id: _alerts[alertIndex].id,
        stationId: _alerts[alertIndex].stationId,
        stationName: _alerts[alertIndex].stationName,
        alertType: _alerts[alertIndex].alertType,
        title: _alerts[alertIndex].title,
        message: _alerts[alertIndex].message,
        createdAt: _alerts[alertIndex].createdAt,
        isRead: true,
        severity: _alerts[alertIndex].severity,
      );
      notifyListeners();
    }
  }

  Station? getStationById(int stationId) {
    try {
      return _stations.firstWhere((station) => station.id == stationId);
    } catch (e) {
      return null;
    }
  }

  List<Alert> getAlertsForStation(int stationId) {
    return _alerts.where((alert) => alert.stationId == stationId).toList();
  }

  List<Alert> getCriticalAlerts() {
    return _alerts.where((alert) => alert.severity == 'critical').toList();
  }
}