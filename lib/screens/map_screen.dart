import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:latlong2/latlong.dart';
import 'package:intl/intl.dart';
import '../providers/app_provider.dart';
import '../models/station.dart';

class MapScreen extends StatefulWidget {
  const MapScreen({super.key});

  @override
  State<MapScreen> createState() => _MapScreenState();
}

class _MapScreenState extends State<MapScreen> {
  final MapController _mapController = MapController();
  Station? _selectedStation;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final appProvider = Provider.of<AppProvider>(context, listen: false);
      if (appProvider.stations.isEmpty) {
        appProvider.loadStations();
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Station Map'),
        actions: [
          IconButton(
            icon: const Icon(Icons.my_location),
            onPressed: _centerOnIndia,
          ),
        ],
      ),
      body: Consumer<AppProvider>(
        builder: (context, appProvider, _) {
          if (appProvider.isLoading && appProvider.stations.isEmpty) {
            return const Center(child: CircularProgressIndicator());
          }

          return Stack(
            children: [
              FlutterMap(
                mapController: _mapController,
                options: MapOptions(
                  initialCenter: const LatLng(20.5937, 78.9629), // Center of India
                  initialZoom: 5.0,
                  minZoom: 4.0,
                  maxZoom: 18.0,
                  onTap: (tapPosition, point) {
                    setState(() {
                      _selectedStation = null;
                    });
                  },
                ),
                children: [
                  TileLayer(
                    urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
                    userAgentPackageName: 'com.sih.aquavision',
                  ),
                  MarkerLayer(
                    markers: appProvider.stations.map((station) {
                      return Marker(
                        point: LatLng(station.latitude, station.longitude),
                        width: 50,
                        height: 50,
                        child: GestureDetector(
                          onTap: () => _selectStation(station),
                          child: Stack(
                            children: [
                              Container(
                                decoration: BoxDecoration(
                                  color: _getMarkerColor(station),
                                  shape: BoxShape.circle,
                                  border: Border.all(
                                    color: Colors.white,
                                    width: 3,
                                  ),
                                  boxShadow: [
                                    BoxShadow(
                                      color: Colors.black.withOpacity(0.3),
                                      blurRadius: 6,
                                      offset: const Offset(0, 3),
                                    ),
                                  ],
                                ),
                                child: Icon(
                                  _getStationIcon(station),
                                  color: Colors.white,
                                  size: 24,
                                ),
                              ),
                              // Status indicator dot
                              if (station.status == 'active')
                                Positioned(
                                  top: 2,
                                  right: 2,
                                  child: Container(
                                    width: 12,
                                    height: 12,
                                    decoration: BoxDecoration(
                                      color: Colors.green,
                                      shape: BoxShape.circle,
                                      border: Border.all(
                                        color: Colors.white,
                                        width: 2,
                                      ),
                                    ),
                                  ),
                                ),
                            ],
                          ),
                        ),
                      );
                    }).toList(),
                  ),
                ],
              ),

              // Station Details Popup
              if (_selectedStation != null)
                Positioned(
                  bottom: 16,
                  left: 16,
                  right: 16,
                  child: _buildStationDetailsCard(_selectedStation!),
                ),

              // Legend
              Positioned(
                top: 16,
                right: 16,
                child: _buildLegend(),
              ),

              // Loading overlay
              if (appProvider.isLoading)
                Positioned(
                  top: 16,
                  left: 16,
                  child: Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 12,
                      vertical: 8,
                    ),
                    decoration: BoxDecoration(
                      color: Colors.white,
                      borderRadius: BorderRadius.circular(8),
                      boxShadow: [
                        BoxShadow(
                          color: Colors.black.withOpacity(0.1),
                          blurRadius: 4,
                          offset: const Offset(0, 2),
                        ),
                      ],
                    ),
                    child: const Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        SizedBox(
                          width: 16,
                          height: 16,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        ),
                        SizedBox(width: 8),
                        Text('Loading stations...'),
                      ],
                    ),
                  ),
                ),
            ],
          );
        },
      ),
    );
  }

  void _selectStation(Station station) {
    setState(() {
      _selectedStation = station;
    });

    // Animate to station location
    _mapController.move(
      LatLng(station.latitude, station.longitude),
      10.0,
    );

    // Load readings for selected station
    final appProvider = Provider.of<AppProvider>(context, listen: false);
    appProvider.loadReadings(station.id);
  }

  void _centerOnIndia() {
    _mapController.move(
      const LatLng(20.5937, 78.9629),
      5.0,
    );
  }

  Color _getMarkerColor(Station station) {
    // If station is inactive, show grey
    if (station.status != 'active') {
      return Colors.grey.shade600;
    }
    
    // Color based on water level
    double waterLevel = station.currentWaterLevel;
    if (waterLevel < 2) return Colors.red.shade700;      // Critical
    if (waterLevel < 4) return Colors.orange.shade700;   // Low
    if (waterLevel < 6) return Colors.yellow.shade700;   // Moderate
    return Colors.green.shade600;                        // Good
  }

  IconData _getStationIcon(Station station) {
    // Different icons based on station status and water level
    if (station.status != 'active') {
      return Icons.sensors_off;
    }
    
    double waterLevel = station.currentWaterLevel;
    if (waterLevel < 2) return Icons.warning;
    if (waterLevel < 4) return Icons.water_drop_outlined;
    return Icons.water_drop;
  }

  String _getWaterLevelStatus(Station station) {
    if (station.status != 'active') return 'Inactive';
    
    double level = station.currentWaterLevel;
    if (level < 2) return 'Critical';
    if (level < 4) return 'Low';
    if (level < 6) return 'Moderate';
    return 'Good';
  }

  Widget _buildStationDetailsCard(Station station) {
    return Card(
      elevation: 8,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(8),
                  decoration: BoxDecoration(
                    color: _getMarkerColor(station).withOpacity(0.1),
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Icon(
                    _getStationIcon(station),
                    color: _getMarkerColor(station),
                    size: 24,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        station.name,
                        style: const TextStyle(
                          fontWeight: FontWeight.bold,
                          fontSize: 16,
                        ),
                      ),
                      Text(
                        station.location,
                        style: TextStyle(
                          color: Colors.grey.shade600,
                          fontSize: 14,
                        ),
                      ),
                    ],
                  ),
                ),
                IconButton(
                  icon: const Icon(Icons.close),
                  onPressed: () {
                    setState(() {
                      _selectedStation = null;
                    });
                  },
                ),
              ],
            ),
            const SizedBox(height: 16),
            Row(
              children: [
                Expanded(
                  child: _buildInfoItem(
                    'Water Level',
                    '${station.currentWaterLevel.toStringAsFixed(1)} m',
                    _getMarkerColor(station),
                  ),
                ),
                Expanded(
                  child: _buildInfoItem(
                    'Status',
                    _getWaterLevelStatus(station),
                    _getMarkerColor(station),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                Expanded(
                  child: _buildInfoItem(
                    'State',
                    station.state,
                    Colors.grey.shade600,
                  ),
                ),
                Expanded(
                  child: _buildInfoItem(
                    'District',
                    station.district,
                    Colors.grey.shade600,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Container(
              padding: const EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: Colors.grey.shade100,
                borderRadius: BorderRadius.circular(8),
              ),
              child: Row(
                children: [
                  Icon(
                    Icons.access_time,
                    size: 16,
                    color: Colors.grey.shade600,
                  ),
                  const SizedBox(width: 4),
                  Text(
                    'Last updated: ${DateFormat('MMM dd, yyyy at HH:mm').format(station.lastUpdated)}',
                    style: TextStyle(
                      fontSize: 12,
                      color: Colors.grey.shade600,
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 12),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton.icon(
                onPressed: () {
                  // Navigate to detailed view or show more information
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(
                      content: Text('View details for ${station.name}'),
                      action: SnackBarAction(
                        label: 'OK',
                        onPressed: () {},
                      ),
                    ),
                  );
                },
                icon: const Icon(Icons.analytics),
                label: const Text('View Details'),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildInfoItem(String label, String value, Color color) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          label,
          style: TextStyle(
            fontSize: 12,
            color: Colors.grey.shade600,
            fontWeight: FontWeight.w500,
          ),
        ),
        const SizedBox(height: 2),
        Text(
          value,
          style: TextStyle(
            fontSize: 14,
            fontWeight: FontWeight.w600,
            color: color,
          ),
        ),
      ],
    );
  }

  Widget _buildLegend() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: [
            const Text(
              'Station Status',
              style: TextStyle(
                fontWeight: FontWeight.w600,
                fontSize: 12,
              ),
            ),
            const SizedBox(height: 8),
            _buildLegendItem(Colors.green.shade600, 'Good (>6m)', Icons.water_drop),
            _buildLegendItem(Colors.yellow.shade700, 'Moderate (4-6m)', Icons.water_drop_outlined),
            _buildLegendItem(Colors.orange.shade700, 'Low (2-4m)', Icons.water_drop_outlined),
            _buildLegendItem(Colors.red.shade700, 'Critical (<2m)', Icons.warning),
            const SizedBox(height: 4),
            _buildLegendItem(Colors.grey.shade600, 'Inactive', Icons.sensors_off),
          ],
        ),
      ),
    );
  }

  Widget _buildLegendItem(Color color, String label, IconData icon) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 4),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            width: 16,
            height: 16,
            decoration: BoxDecoration(
              color: color,
              shape: BoxShape.circle,
            ),
            child: Icon(
              icon,
              color: Colors.white,
              size: 10,
            ),
          ),
          const SizedBox(width: 6),
          Text(
            label,
            style: const TextStyle(fontSize: 10),
          ),
        ],
      ),
    );
  }
}