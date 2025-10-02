import 'package:flutter/material.dart';
import 'package:fl_chart/fl_chart.dart';
import 'package:provider/provider.dart';
import '../services/ml_service.dart';
import '../models/station.dart';
import '../providers/app_provider.dart';

class MLPredictionScreen extends StatefulWidget {
  final Station? station;

  const MLPredictionScreen({Key? key, this.station}) : super(key: key);

  @override
  State<MLPredictionScreen> createState() => _MLPredictionScreenState();
}

class _MLPredictionScreenState extends State<MLPredictionScreen> {
  bool _isLoading = false;
  Map<String, dynamic>? _currentPrediction;
  List<Map<String, dynamic>> _trendPredictions = [];
  Map<String, dynamic>? _modelStatus;
  bool _isTraining = false;

  @override
  void initState() {
    super.initState();
    _loadModelStatus();
    if (widget.station != null) {
      _loadPrediction();
      _loadTrendPrediction();
    }
  }

  Future<void> _loadModelStatus() async {
    final status = await MLService.getModelStatus();
    if (mounted) {
      setState(() {
        _modelStatus = status;
      });
    }
  }

  Future<void> _loadPrediction() async {
    if (widget.station == null) return;

    setState(() => _isLoading = true);

    final prediction = await MLService.predictWaterLevel(
      latitude: widget.station!.latitude,
      longitude: widget.station!.longitude,
    );

    if (mounted) {
      setState(() {
        _currentPrediction = prediction;
        _isLoading = false;
      });
    }
  }

  Future<void> _loadTrendPrediction() async {
    if (widget.station == null) return;

    final trendData = await MLService.predictTrend(
      latitude: widget.station!.latitude,
      longitude: widget.station!.longitude,
      monthsAhead: 6,
    );

    if (mounted && trendData != null && trendData['status'] == 'success') {
      setState(() {
        _trendPredictions = List<Map<String, dynamic>>.from(
          trendData['trend_predictions'] ?? []
        );
      });
    }
  }

  Future<void> _trainModels() async {
    setState(() => _isTraining = true);

    final result = await MLService.trainModels();

    if (mounted) {
      setState(() => _isTraining = false);

      if (result != null && result['status'] == 'success') {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('✅ Models trained successfully!'),
            backgroundColor: Colors.green,
          ),
        );
        _loadModelStatus();
        if (widget.station != null) {
          _loadPrediction();
          _loadTrendPrediction();
        }
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('❌ Model training failed'),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('ML Predictions'),
        backgroundColor: Colors.blue,
        foregroundColor: Colors.white,
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: widget.station != null ? _loadPrediction : null,
          ),
        ],
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            _buildModelStatusCard(),
            const SizedBox(height: 16),
            if (widget.station != null) ...[
              _buildCurrentPredictionCard(),
              const SizedBox(height: 16),
              _buildTrendChart(),
              const SizedBox(height: 16),
              _buildSeasonalPredictions(),
            ] else
              _buildNoStationSelected(),
          ],
        ),
      ),
    );
  }

  Widget _buildModelStatusCard() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                const Text(
                  'ML Model Status',
                  style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                ),
                if (_isTraining)
                  const SizedBox(
                    width: 20,
                    height: 20,
                    child: CircularProgressIndicator(strokeWidth: 2),
                  ),
              ],
            ),
            const SizedBox(height: 12),
            if (_modelStatus != null) ...[
              if (_modelStatus!['model_info']?['is_trained'] == true) ...[
                _buildStatusRow('Status', '✅ Trained', Colors.green),
                _buildStatusRow(
                  'Best Model',
                  _modelStatus!['model_info']['best_model'] ?? 'Unknown',
                  Colors.blue,
                ),
                _buildStatusRow(
                  'Features',
                  '${_modelStatus!['model_info']['feature_count'] ?? 0}',
                  Colors.orange,
                ),
                if (_modelStatus!['model_info']['training_date'] != null)
                  _buildStatusRow(
                    'Trained',
                    _formatDate(_modelStatus!['model_info']['training_date']),
                    Colors.grey,
                  ),
              ] else ...[
                _buildStatusRow('Status', '❌ Not Trained', Colors.red),
                const SizedBox(height: 12),
                ElevatedButton.icon(
                  onPressed: _isTraining ? null : _trainModels,
                  icon: const Icon(Icons.psychology),
                  label: Text(_isTraining ? 'Training...' : 'Train Models'),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.blue,
                    foregroundColor: Colors.white,
                  ),
                ),
              ],
            ] else
              const CircularProgressIndicator(),
          ],
        ),
      ),
    );
  }

  Widget _buildStatusRow(String label, String value, Color color) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(label, style: const TextStyle(fontWeight: FontWeight.w500)),
          Text(value, style: TextStyle(color: color, fontWeight: FontWeight.bold)),
        ],
      ),
    );
  }

  Widget _buildCurrentPredictionCard() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(Icons.water_drop, color: Colors.blue),
                const SizedBox(width: 8),
                Text(
                  'Current Prediction - ${widget.station?.name ?? 'Station'}',
                  style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                ),
              ],
            ),
            const SizedBox(height: 16),
            if (_isLoading)
              const Center(child: CircularProgressIndicator())
            else if (_currentPrediction != null && _currentPrediction!['status'] == 'success') ...[
              _buildPredictionInfo(),
            ] else
              const Text('Unable to load prediction'),
          ],
        ),
      ),
    );
  }

  Widget _buildPredictionInfo() {
    final prediction = _currentPrediction!['prediction'];
    final waterLevel = prediction['water_level'];
    final confidence = prediction['confidence'];
    final status = prediction['status'];

    Color statusColor = Colors.green;
    IconData statusIcon = Icons.check_circle;

    switch (status) {
      case 'critical':
        statusColor = Colors.red;
        statusIcon = Icons.error;
        break;
      case 'moderate':
        statusColor = Colors.orange;
        statusIcon = Icons.warning;
        break;
      case 'good':
        statusColor = Colors.green;
        statusIcon = Icons.check_circle;
        break;
    }

    return Column(
      children: [
        Container(
          padding: const EdgeInsets.all(20),
          decoration: BoxDecoration(
            color: statusColor.withOpacity(0.1),
            borderRadius: BorderRadius.circular(12),
            border: Border.all(color: statusColor.withOpacity(0.3)),
          ),
          child: Column(
            children: [
              Icon(statusIcon, size: 40, color: statusColor),
              const SizedBox(height: 8),
              Text(
                '${waterLevel.toStringAsFixed(1)} meters',
                style: TextStyle(
                  fontSize: 28,
                  fontWeight: FontWeight.bold,
                  color: statusColor,
                ),
              ),
              Text(
                status.toUpperCase(),
                style: TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.w600,
                  color: statusColor,
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 16),
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceAround,
          children: [
            _buildMetric('Confidence', '${confidence.toStringAsFixed(1)}%'),
            _buildMetric('Type', 'ML Prediction'),
            _buildMetric('Updated', 'Now'),
          ],
        ),
      ],
    );
  }

  Widget _buildMetric(String label, String value) {
    return Column(
      children: [
        Text(
          value,
          style: const TextStyle(
            fontSize: 16,
            fontWeight: FontWeight.bold,
            color: Colors.blue,
          ),
        ),
        Text(
          label,
          style: TextStyle(
            fontSize: 12,
            color: Colors.grey[600],
          ),
        ),
      ],
    );
  }

  Widget _buildTrendChart() {
    if (_trendPredictions.isEmpty) {
      return const Card(
        child: Padding(
          padding: EdgeInsets.all(16),
          child: Text('Loading trend predictions...'),
        ),
      );
    }

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              '6-Month Trend Prediction',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 16),
            SizedBox(
              height: 200,
              child: LineChart(
                LineChartData(
                  gridData: const FlGridData(show: true),
                  titlesData: FlTitlesData(
                    leftTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
                        reservedSize: 40,
                        getTitlesWidget: (value, meta) {
                          return Text('${value.toInt()}m');
                        },
                      ),
                    ),
                    bottomTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
                        getTitlesWidget: (value, meta) {
                          if (value.toInt() < _trendPredictions.length) {
                            return Text(_trendPredictions[value.toInt()]['month_name'].substring(0, 3));
                          }
                          return const Text('');
                        },
                      ),
                    ),
                    rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
                    topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
                  ),
                  borderData: FlBorderData(show: true),
                  lineBarsData: [
                    LineChartBarData(
                      spots: _trendPredictions.asMap().entries.map((entry) {
                        return FlSpot(
                          entry.key.toDouble(),
                          entry.value['predicted_level'].toDouble(),
                        );
                      }).toList(),
                      isCurved: true,
                      color: Colors.blue,
                      barWidth: 3,
                      belowBarData: BarAreaData(
                        show: true,
                        color: Colors.blue.withOpacity(0.1),
                      ),
                      dotData: const FlDotData(show: true),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildSeasonalPredictions() {
    final seasons = ['monsoon', 'summer', 'winter', 'post_monsoon'];
    
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'Seasonal Predictions',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 16),
            GridView.builder(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                crossAxisCount: 2,
                childAspectRatio: 1.5,
                crossAxisSpacing: 8,
                mainAxisSpacing: 8,
              ),
              itemCount: seasons.length,
              itemBuilder: (context, index) {
                return _buildSeasonCard(seasons[index]);
              },
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildSeasonCard(String season) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: _getSeasonColor(season).withOpacity(0.1),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: _getSeasonColor(season).withOpacity(0.3)),
      ),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(
            _getSeasonIcon(season),
            color: _getSeasonColor(season),
            size: 24,
          ),
          const SizedBox(height: 4),
          Text(
            season.replaceAll('_', ' ').toUpperCase(),
            style: TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.bold,
              color: _getSeasonColor(season),
            ),
            textAlign: TextAlign.center,
          ),
          const SizedBox(height: 4),
          FutureBuilder<Map<String, dynamic>?>(
            future: MLService.getSeasonalPrediction(
              latitude: widget.station?.latitude ?? 0,
              longitude: widget.station?.longitude ?? 0,
              season: season,
            ),
            builder: (context, snapshot) {
              if (snapshot.hasData && snapshot.data?['status'] == 'success') {
                final level = snapshot.data!['prediction']['water_level'];
                return Text(
                  '${level.toStringAsFixed(1)}m',
                  style: TextStyle(
                    fontSize: 14,
                    fontWeight: FontWeight.bold,
                    color: _getSeasonColor(season),
                  ),
                );
              }
              return const SizedBox(
                width: 12,
                height: 12,
                child: CircularProgressIndicator(strokeWidth: 1),
              );
            },
          ),
        ],
      ),
    );
  }

  Color _getSeasonColor(String season) {
    switch (season) {
      case 'monsoon': return Colors.green;
      case 'summer': return Colors.red;
      case 'winter': return Colors.blue;
      case 'post_monsoon': return Colors.orange;
      default: return Colors.grey;
    }
  }

  IconData _getSeasonIcon(String season) {
    switch (season) {
      case 'monsoon': return Icons.umbrella;
      case 'summer': return Icons.wb_sunny;
      case 'winter': return Icons.ac_unit;
      case 'post_monsoon': return Icons.grain;
      default: return Icons.help;
    }
  }

  Widget _buildNoStationSelected() {
    return Consumer<AppProvider>(
      builder: (context, appProvider, _) {
        if (appProvider.stations.isEmpty) {
          return Card(
            child: Padding(
              padding: const EdgeInsets.all(32),
              child: Column(
                children: [
                  const Icon(Icons.refresh, size: 64, color: Colors.grey),
                  const SizedBox(height: 16),
                  const Text(
                    'Loading Stations...',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                  ),
                  const SizedBox(height: 8),
                  const Text(
                    'Please wait while we load station data.',
                    textAlign: TextAlign.center,
                    style: TextStyle(color: Colors.grey),
                  ),
                  const SizedBox(height: 16),
                  ElevatedButton(
                    onPressed: () => appProvider.refreshData(),
                    child: const Text('Refresh Stations'),
                  ),
                ],
              ),
            ),
          );
        }
        
        return Card(
          child: Padding(
            padding: const EdgeInsets.all(32),
            child: Column(
              children: [
                const Icon(Icons.location_on, size: 64, color: Colors.blue),
                const SizedBox(height: 16),
                const Text(
                  'Select a Station for ML Predictions',
                  style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 16),
                Text(
                  'Choose from ${appProvider.stations.length} available stations:',
                  textAlign: TextAlign.center,
                  style: const TextStyle(color: Colors.grey),
                ),
                const SizedBox(height: 16),
                DropdownButton<int>(
                  isExpanded: true,
                  hint: const Text('Select a station for predictions'),
                  items: appProvider.stations.map((station) {
                    return DropdownMenuItem<int>(
                      value: station.id,
                      child: Text('${station.name} - ${station.location}'),
                    );
                  }).toList(),
                  onChanged: (stationId) {
                    if (stationId != null) {
                      final selectedStation = appProvider.stations.firstWhere(
                        (s) => s.id == stationId,
                      );
                      Navigator.of(context).pushReplacement(
                        MaterialPageRoute(
                          builder: (context) => MLPredictionScreen(station: selectedStation),
                        ),
                      );
                    }
                  },
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  String _formatDate(String isoDate) {
    try {
      final date = DateTime.parse(isoDate);
      return '${date.day}/${date.month}/${date.year}';
    } catch (e) {
      return 'Unknown';
    }
  }
}