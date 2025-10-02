import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import '../models/station.dart';

class WaterLevelCard extends StatelessWidget {
  final Station station;

  const WaterLevelCard({
    super.key,
    required this.station,
  });

  @override
  Widget build(BuildContext context) {
    final waterLevel = station.currentWaterLevel;
    final Color levelColor = _getWaterLevelColor(waterLevel);
    final String status = _getWaterLevelStatus(waterLevel);

    return SizedBox(
      width: 180,
      child: Card(
        elevation: 2,
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Icon(
                    Icons.water_drop,
                    color: levelColor,
                    size: 20,
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      station.name,
                      style: const TextStyle(
                        fontWeight: FontWeight.w600,
                        fontSize: 12,
                      ),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              Text(
                '${waterLevel.toStringAsFixed(1)} m',
                style: TextStyle(
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                  color: levelColor,
                ),
              ),
              const SizedBox(height: 4),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                decoration: BoxDecoration(
                  color: levelColor.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Text(
                  status,
                  style: TextStyle(
                    fontSize: 10,
                    fontWeight: FontWeight.w500,
                    color: levelColor,
                  ),
                ),
              ),
              const Spacer(),
              Text(
                station.location,
                style: TextStyle(
                  fontSize: 10,
                  color: Colors.grey.shade600,
                ),
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
              ),
              Text(
                'Updated: ${DateFormat('HH:mm').format(station.lastUpdated)}',
                style: TextStyle(
                  fontSize: 9,
                  color: Colors.grey.shade500,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Color _getWaterLevelColor(double level) {
    if (level < 5) return Colors.red;
    if (level < 10) return Colors.orange;
    if (level < 15) return Colors.yellow.shade700;
    return Colors.green;
  }

  String _getWaterLevelStatus(double level) {
    if (level < 5) return 'Critical';
    if (level < 10) return 'Low';
    if (level < 15) return 'Moderate';
    return 'Good';
  }
}