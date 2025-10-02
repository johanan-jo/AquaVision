enum AlertType { quality, drought, flood, recharge, maintenance, emergency }

class Alert {
  final int id;
  final int stationId;
  final String? stationName;
  final String alertType;
  final String title;
  final String message;
  final DateTime createdAt;
  final bool isRead;
  final String severity; // low, medium, high, critical

  Alert({
    required this.id,
    required this.stationId,
    this.stationName,
    required this.alertType,
    required this.title,
    required this.message,
    required this.createdAt,
    this.isRead = false,
    required this.severity,
  });

  // For backward compatibility
  DateTime get timestamp => createdAt;
  AlertType get type {
    switch (alertType) {
      case 'quality':
        return AlertType.quality;
      case 'drought':
        return AlertType.drought;
      case 'flood':
        return AlertType.flood;
      case 'recharge':
        return AlertType.recharge;
      case 'maintenance':
        return AlertType.maintenance;
      case 'emergency':
        return AlertType.emergency;
      default:
        return AlertType.emergency;
    }
  }

  factory Alert.fromJson(Map<String, dynamic> json) {
    return Alert(
      id: json['id'],
      stationId: json['station_id'],
      stationName: json['station_name'],
      alertType: json['alert_type'],
      title: json['title'],
      message: json['message'],
      createdAt: DateTime.parse(json['created_at']),
      isRead: json['is_read'] ?? false,
      severity: json['severity'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'station_id': stationId,
      'station_name': stationName,
      'alert_type': alertType,
      'title': title,
      'message': message,
      'created_at': createdAt.toIso8601String(),
      'is_read': isRead,
      'severity': severity,
    };
  }
}