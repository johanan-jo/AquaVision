from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from sqlalchemy import func
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    """User model for authentication"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100), nullable=True)
    role = db.Column(db.String(20), nullable=False, default='viewer')  # admin, operator, viewer
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self, include_sensitive=False):
        """Convert user to dictionary"""
        data = {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
        if include_sensitive:
            data['updated_at'] = self.updated_at.isoformat()
        return data
    
    def __repr__(self):
        return f'<User {self.username}>'

class Station(db.Model):
    """DWLR Station model"""
    __tablename__ = 'stations'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200), nullable=True)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    state = db.Column(db.String(50), nullable=True)
    district = db.Column(db.String(50), nullable=True)
    status = db.Column(db.String(20), default='active', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    readings = db.relationship('Reading', backref='station', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert station to dictionary"""
        latest_reading = Reading.query.filter_by(station_id=self.id).order_by(Reading.date.desc()).first()
        
        return {
            'id': self.id,
            'name': self.name or '',
            'location': self.location or f"{self.district}, {self.state}" if self.district and self.state else '',
            'latitude': self.latitude,
            'longitude': self.longitude,
            'state': self.state or '',
            'district': self.district or '',
            'status': self.status or 'active',
            'current_water_level': latest_reading.water_level_m if latest_reading else None,
            'last_updated': latest_reading.date.isoformat() if latest_reading else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def get_latest_reading(self):
        """Get the latest reading for this station"""
        return Reading.query.filter_by(station_id=self.id).order_by(Reading.date.desc()).first()
    
    def get_recent_readings(self, days=7):
        """Get readings from the last N days for this station"""
        from datetime import datetime, timedelta
        start_date = datetime.utcnow() - timedelta(days=days)
        return Reading.query.filter_by(station_id=self.id).filter(
            Reading.date >= start_date
        ).order_by(Reading.date.desc()).all()
    
    def __repr__(self):
        return f'<Station {self.name}>'


class Reading(db.Model):
    """Water level reading model"""
    __tablename__ = 'readings'
    
    id = db.Column(db.Integer, primary_key=True)
    station_id = db.Column(db.Integer, db.ForeignKey('stations.id'), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    water_level_m = db.Column(db.Float, nullable=False)
    temperature_c = db.Column(db.Float, nullable=True)
    rainfall_mm = db.Column(db.Float, nullable=True, default=0.0)
    ph = db.Column(db.Float, nullable=True)
    dissolved_oxygen_mg_l = db.Column(db.Float, nullable=True)
    depth_m = db.Column(db.Float, nullable=True)
    quality = db.Column(db.String(20), nullable=True, default='Good')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Indexes for better query performance
    __table_args__ = (
        db.Index('idx_station_date', 'station_id', 'date'),
        db.Index('idx_station_water_level', 'station_id', 'water_level_m'),
    )
    
    def to_dict(self):
        """Convert reading to dictionary"""
        return {
            'id': self.id,
            'station_id': self.station_id,
            'date': self.date.isoformat(),
            'water_level_m': self.water_level_m,
            'temperature_c': self.temperature_c,
            'rainfall_mm': self.rainfall_mm,
            'ph': self.ph,
            'dissolved_oxygen_mg_l': self.dissolved_oxygen_mg_l,
            'depth_m': self.depth_m,
            'quality': self.quality,
            'created_at': self.created_at.isoformat()
        }
    
    @staticmethod
    def get_latest_by_station(station_id):
        """Get latest reading for a station"""
        return Reading.query.filter_by(station_id=station_id).order_by(Reading.date.desc()).first()
    
    @staticmethod
    def get_readings_by_date_range(station_id, start_date, end_date):
        """Get readings for a station within date range"""
        return Reading.query.filter(
            Reading.station_id == station_id,
            Reading.date >= start_date,
            Reading.date <= end_date
        ).order_by(Reading.date.asc()).all()
    
    @staticmethod
    def get_last_n_days(station_id, days=7):
        """Get readings for last N days"""
        from datetime import datetime, timedelta
        start_date = datetime.utcnow() - timedelta(days=days)
        return Reading.query.filter(
            Reading.station_id == station_id,
            Reading.date >= start_date
        ).order_by(Reading.date.asc()).all()
    
    def __repr__(self):
        return f'<Reading Station:{self.station_id} Level:{self.water_level_m}m Date:{self.date}>'


class Alert(db.Model):
    """Alert model for storing generated alerts"""
    __tablename__ = 'alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    station_id = db.Column(db.Integer, db.ForeignKey('stations.id'), nullable=False)
    alert_type = db.Column(db.String(50), nullable=False)  # 'drought', 'recharge', 'maintenance', 'emergency'
    severity = db.Column(db.String(20), nullable=False)  # 'low', 'medium', 'high', 'critical'
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    is_read = db.Column(db.Boolean, default=False)
    triggered_at = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at = db.Column(db.DateTime, nullable=True)
    
    # Relationship
    station_rel = db.relationship('Station', backref='alerts', lazy=True)
    
    def to_dict(self):
        """Convert alert to dictionary"""
        return {
            'id': self.id,
            'station_id': self.station_id,
            'station_name': self.station_rel.name if self.station_rel else None,
            'alert_type': self.alert_type,
            'severity': self.severity,
            'title': self.title,
            'message': self.message,
            'is_active': self.is_active,
            'is_read': self.is_read,
            'triggered_at': self.triggered_at.isoformat(),
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None
        }
    
    def __repr__(self):
        return f'<Alert {self.alert_type}:{self.severity} Station:{self.station_id}>'