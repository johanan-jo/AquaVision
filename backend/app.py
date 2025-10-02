from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Configure CORS - Allow all origins for mobile app access
    CORS(app, 
         origins="*", 
         allow_headers="*", 
         methods="*",
         supports_credentials=True,
         expose_headers="*")
    
    # Configure JWT
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'aquavision-jwt-secret-key-2024')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(days=7)
    jwt = JWTManager(app)
    
    # Configure app
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'aquavision-secret-key-2024')
    app.config['DEBUG'] = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Initialize database
    from database import init_database, create_tables, seed_demo_data
    db = init_database(app)
    
    # Create tables on first run
    create_tables(app)
    seed_demo_data(app)
    
    # Register auth routes
    from auth_routes import auth_bp
    app.register_blueprint(auth_bp)
    
    # Import routes
    register_routes(app)
    
    return app

def register_routes(app):
    """Register all API routes"""
    
    @app.route('/')
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'success',
            'message': 'AquaVision Backend API is running!',
            'version': '1.0.0',
            'timestamp': datetime.utcnow().isoformat()
        })
    
    @app.route('/api/health', methods=['GET'])
    def api_health_check():
        """API Health check endpoint"""
        return jsonify({
            'status': 'success',
            'message': 'AquaVision Backend API is running!',
            'version': '1.0.0',
            'timestamp': datetime.utcnow().isoformat()
        })
    
    @app.route('/api/stations', methods=['GET'])
    def get_stations():
        """Get all DWLR stations"""
        try:
            from models import Station
            
            stations = Station.query.all()
            stations_data = []
            
            for station in stations:
                # Get latest reading
                latest_reading = station.get_latest_reading()
                
                # Use the actual station status from database
                status = station.status or 'active'
                
                station_data = {
                    'id': station.id,
                    'name': station.name,
                    'location': station.location,
                    'latitude': station.latitude,
                    'longitude': station.longitude,
                    'state': station.state,
                    'district': station.district,
                    'status': status,
                    'created_at': station.created_at.isoformat(),
                    'latest_reading': {
                        'water_level_m': latest_reading.water_level_m if latest_reading else 0,
                        'quality': latest_reading.quality if latest_reading else 'Unknown',
                        'temperature_c': latest_reading.temperature_c if latest_reading else 0,
                        'date': latest_reading.date.isoformat() if latest_reading else None
                    }
                }
                stations_data.append(station_data)
            
            return jsonify({
                'status': 'success',
                'data': stations_data,
                'count': len(stations_data)
            })
            
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/api/stations/<int:station_id>', methods=['GET'])
    def get_station(station_id):
        """Get specific station details"""
        try:
            from models import Station
            
            station = Station.query.get_or_404(station_id)
            
            # Get recent readings
            recent_readings = station.get_recent_readings(days=7)
            readings_data = []
            
            for reading in recent_readings:
                readings_data.append({
                    'id': reading.id,
                    'date': reading.date.isoformat(),
                    'water_level_m': reading.water_level_m,
                    'temperature_c': reading.temperature_c,
                    'rainfall_mm': reading.rainfall_mm,
                    'ph': reading.ph,
                    'dissolved_oxygen_mg_l': reading.dissolved_oxygen_mg_l,
                    'depth_m': reading.depth_m,
                    'quality': reading.quality
                })
            
            # Calculate status based on latest reading
            latest_reading = station.get_latest_reading()
            status = 'active' if latest_reading and (datetime.utcnow() - latest_reading.date).days < 7 else 'inactive'
            
            return jsonify({
                'status': 'success',
                'data': {
                    'id': station.id,
                    'name': station.name,
                    'location': station.location,
                    'latitude': station.latitude,
                    'longitude': station.longitude,
                    'state': station.state,
                    'district': station.district,
                    'status': status,
                    'created_at': station.created_at.isoformat(),
                    'recent_readings': readings_data
                }
            })
            
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/api/stations/<int:station_id>/readings', methods=['GET'])
    def get_station_readings(station_id):
        """Get readings for a specific station"""
        try:
            from models import Reading, Station
            
            # Check if station exists
            station = Station.query.get(station_id)
            if not station:
                return jsonify({
                    'status': 'error',
                    'message': 'Station not found'
                }), 404
            
            # Get query parameters
            days = request.args.get('days', default=30, type=int)
            limit = request.args.get('limit', default=100, type=int)
            
            # Build query for station readings
            query = Reading.query.filter(Reading.station_id == station_id)
            
            # Filter by date range
            if days:
                start_date = datetime.utcnow() - timedelta(days=days)
                query = query.filter(Reading.date >= start_date)
            
            # Order by date and limit
            readings = query.order_by(Reading.date.desc()).limit(limit).all()
            
            readings_data = []
            for reading in readings:
                readings_data.append({
                    'id': reading.id,
                    'station_id': reading.station_id,
                    'date': reading.date.isoformat(),
                    'water_level_m': reading.water_level_m,
                    'temperature_c': reading.temperature_c,
                    'rainfall_mm': reading.rainfall_mm,
                    'ph': reading.ph,
                    'dissolved_oxygen_mg_l': reading.dissolved_oxygen_mg_l,
                    'depth_m': reading.depth_m,
                    'quality': reading.quality
                })
            
            return jsonify({
                'status': 'success',
                'message': f'Found {len(readings)} readings for station {station.name}',
                'count': len(readings),
                'data': readings_data
            })
            
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/api/readings', methods=['GET'])
    def get_readings():
        """Get water readings with optional filters"""
        try:
            from models import Reading, Station
            
            # Get query parameters
            station_id = request.args.get('station_id', type=int)
            days = request.args.get('days', default=30, type=int)
            limit = request.args.get('limit', default=100, type=int)
            
            # Build query
            query = Reading.query.join(Station)
            
            if station_id:
                query = query.filter(Reading.station_id == station_id)
            
            # Filter by date range
            if days:
                start_date = datetime.utcnow() - timedelta(days=days)
                query = query.filter(Reading.date >= start_date)
            
            # Order by date and limit
            readings = query.order_by(Reading.date.desc()).limit(limit).all()
            
            readings_data = []
            for reading in readings:
                readings_data.append({
                    'id': reading.id,
                    'station_id': reading.station_id,
                    'station_name': reading.station.name,
                    'date': reading.date.isoformat(),
                    'water_level_m': reading.water_level_m,
                    'temperature_c': reading.temperature_c,
                    'rainfall_mm': reading.rainfall_mm,
                    'ph': reading.ph,
                    'dissolved_oxygen_mg_l': reading.dissolved_oxygen_mg_l,
                    'depth_m': reading.depth_m,
                    'quality': reading.quality
                })
            
            return jsonify({
                'status': 'success',
                'data': readings_data,
                'count': len(readings_data),
                'filters': {
                    'station_id': station_id,
                    'days': days,
                    'limit': limit
                }
            })
            
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/api/latest', methods=['GET'])
    def get_latest_readings():
        """Get latest reading for each station"""
        try:
            from models import Station
            
            stations = Station.query.all()
            latest_data = []
            
            for station in stations:
                latest_reading = station.get_latest_reading()
                
                if latest_reading:
                    latest_data.append({
                        'station_id': station.id,
                        'station_name': station.name,
                        'location': station.location,
                        'latitude': station.latitude,
                        'longitude': station.longitude,
                        'state': station.state,
                        'reading': {
                            'id': latest_reading.id,
                            'date': latest_reading.date.isoformat(),
                            'water_level_m': latest_reading.water_level_m,
                            'temperature_c': latest_reading.temperature_c,
                            'rainfall_mm': latest_reading.rainfall_mm,
                            'ph': latest_reading.ph,
                            'dissolved_oxygen_mg_l': latest_reading.dissolved_oxygen_mg_l,
                            'depth_m': latest_reading.depth_m,
                            'quality': latest_reading.quality
                        }
                    })
            
            return jsonify({
                'status': 'success',
                'data': latest_data,
                'count': len(latest_data)
            })
            
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/api/alerts', methods=['GET'])
    def get_alerts():
        """Get system alerts"""
        try:
            from models import Alert
            
            # Get query parameters
            station_id = request.args.get('station_id', type=int)
            severity = request.args.get('severity')
            unread_only = request.args.get('unread_only', 'false').lower() == 'true'
            limit = request.args.get('limit', default=50, type=int)
            
            # Build query
            query = Alert.query
            
            if station_id:
                query = query.filter(Alert.station_id == station_id)
            
            if severity:
                query = query.filter(Alert.severity == severity)
            
            if unread_only:
                query = query.filter(Alert.is_read == False)
            
            # Order by creation date and limit
            alerts = query.order_by(Alert.triggered_at.desc()).limit(limit).all()
            
            alerts_data = []
            for alert in alerts:
                alerts_data.append({
                    'id': alert.id,
                    'station_id': alert.station_id,
                    'station_name': alert.station_rel.name if alert.station_rel else None,
                    'alert_type': alert.alert_type,
                    'severity': alert.severity,
                    'title': alert.title,
                    'message': alert.message,
                    'is_read': alert.is_read,
                    'created_at': alert.triggered_at.isoformat()
                })
            
            return jsonify({
                'status': 'success',
                'data': alerts_data,
                'count': len(alerts_data),
                'filters': {
                    'station_id': station_id,
                    'severity': severity,
                    'unread_only': unread_only,
                    'limit': limit
                }
            })
            
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/api/alerts/<int:alert_id>/read', methods=['POST'])
    def mark_alert_read(alert_id):
        """Mark alert as read"""
        try:
            from models import db, Alert
            
            alert = Alert.query.get_or_404(alert_id)
            alert.is_read = True
            db.session.commit()
            
            return jsonify({
                'status': 'success',
                'message': 'Alert marked as read'
            })
            
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/api/analytics', methods=['GET'])
    def get_analytics():
        """Get system analytics and statistics"""
        try:
            from models import db, Station, Reading, Alert
            from sqlalchemy import func
            
            # Basic counts
            total_stations = Station.query.count()
            total_readings = Reading.query.count()
            total_alerts = Alert.query.count()
            unread_alerts = Alert.query.filter(Alert.is_read == False).count()
            
            # Active stations (those with readings in last 7 days)
            week_ago = datetime.utcnow() - timedelta(days=7)
            active_stations = db.session.query(Station.id).join(Reading).filter(
                Reading.date >= week_ago
            ).distinct().count()
            
            # Water level statistics
            avg_water_level = db.session.query(func.avg(Reading.water_level_m)).scalar()
            min_water_level = db.session.query(func.min(Reading.water_level_m)).scalar()
            max_water_level = db.session.query(func.max(Reading.water_level_m)).scalar()
            
            # Temperature statistics  
            avg_temperature = db.session.query(func.avg(Reading.temperature_c)).scalar()
            min_temperature = db.session.query(func.min(Reading.temperature_c)).scalar()
            max_temperature = db.session.query(func.max(Reading.temperature_c)).scalar()
            
            # pH statistics
            avg_ph = db.session.query(func.avg(Reading.ph)).scalar()
            min_ph = db.session.query(func.min(Reading.ph)).scalar()
            max_ph = db.session.query(func.max(Reading.ph)).scalar()
            
            # Readings by quality
            quality_distribution = db.session.query(
                Reading.quality, func.count(Reading.id)
            ).group_by(Reading.quality).all()
            
            quality_stats = {}
            for quality, count in quality_distribution:
                quality_stats[quality] = count
            
            # Alerts by severity
            severity_distribution = db.session.query(
                Alert.severity, func.count(Alert.id)
            ).group_by(Alert.severity).all()
            
            severity_stats = {}
            for severity, count in severity_distribution:
                severity_stats[severity] = count
            
            # Station status distribution
            stations = Station.query.all()
            active_count = 0
            inactive_count = 0
            
            for station in stations:
                latest_reading = station.get_latest_reading()
                if latest_reading and (datetime.utcnow() - latest_reading.date).days <= 7:
                    active_count += 1
                else:
                    inactive_count += 1
            
            return jsonify({
                'status': 'success',
                'data': {
                    'overview': {
                        'total_stations': total_stations,
                        'active_stations': active_count,
                        'inactive_stations': inactive_count,
                        'total_readings': total_readings,
                        'total_alerts': total_alerts,
                        'unread_alerts': unread_alerts
                    },
                    'water_levels': {
                        'average': round(float(avg_water_level), 2) if avg_water_level else None,
                        'minimum': round(float(min_water_level), 2) if min_water_level else None,
                        'maximum': round(float(max_water_level), 2) if max_water_level else None,
                        'unit': 'meters'
                    },
                    'temperature': {
                        'average': round(float(avg_temperature), 2) if avg_temperature else None,
                        'minimum': round(float(min_temperature), 2) if min_temperature else None,
                        'maximum': round(float(max_temperature), 2) if max_temperature else None,
                        'unit': 'celsius'
                    },
                    'ph_levels': {
                        'average': round(float(avg_ph), 2) if avg_ph else None,
                        'minimum': round(float(min_ph), 2) if min_ph else None,
                        'maximum': round(float(max_ph), 2) if max_ph else None
                    },
                    'quality_distribution': quality_stats,
                    'alert_severity_distribution': severity_stats,
                    'station_status': {
                        'active': active_count,
                        'inactive': inactive_count,
                        'total': total_stations
                    }
                }
            })
            
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/api/stats', methods=['GET'])
    def get_statistics():
        """Get system statistics"""
        try:
            from models import Station, Reading, Alert
            
            # Basic counts
            total_stations = Station.query.count()
            total_readings = Reading.query.count()
            unread_alerts = Alert.query.filter(Alert.is_read == False).count()
            
            # Active stations (with readings in last 7 days)
            week_ago = datetime.utcnow() - timedelta(days=7)
            active_stations = Station.query.join(Reading).filter(
                Reading.date >= week_ago
            ).distinct().count()
            
            # Quality distribution from latest readings
            quality_stats = {}
            stations = Station.query.all()
            for station in stations:
                latest = station.get_latest_reading()
                if latest:
                    quality = latest.quality
                    quality_stats[quality] = quality_stats.get(quality, 0) + 1
            
            return jsonify({
                'status': 'success',
                'data': {
                    'total_stations': total_stations,
                    'active_stations': active_stations,
                    'total_readings': total_readings,
                    'unread_alerts': unread_alerts,
                    'quality_distribution': quality_stats,
                    'last_updated': datetime.utcnow().isoformat()
                }
            })
            
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500

if __name__ == '__main__':
    app = create_app()
    
    print("\n🌊 Starting AquaVision Backend Server...")
    print("📊 Dashboard: http://localhost:5000")
    print("🔗 API Base: http://localhost:5000/api")
    print("📚 Available Endpoints:")
    print("   GET  /api/stations          - List all stations")
    print("   GET  /api/stations/{id}     - Get station details")
    print("   GET  /api/readings          - Get water readings")
    print("   GET  /api/latest            - Latest readings")
    print("   GET  /api/alerts            - System alerts")
    print("   GET  /api/stats             - System statistics")
    
    app.run(
        host='0.0.0.0',
        port=int(os.getenv('PORT', 5000)),
        debug=app.config['DEBUG']
    )