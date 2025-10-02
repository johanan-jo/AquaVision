# AquaVision Backend

Flask-based REST API backend for the AquaVision groundwater monitoring system. Provides real-time data access for DWLR (Digital Water Level Recorder) stations across India.

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.8+
- PostgreSQL 12+
- Git

### 2. Installation

```bash
# Clone and navigate
git clone <repository-url>
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### 3. Database Setup

```bash
# Install PostgreSQL and create database
createdb aquavision_db

# Copy environment file
copy .env.example .env

# Edit .env with your database credentials
# DB_PASSWORD=your_postgres_password
```

### 4. Run the Server

```bash
# Start Flask development server
python app.py

# Server will start at http://localhost:5000
```

## 📊 API Endpoints

### Station Management
- `GET /api/stations` - List all DWLR stations
- `GET /api/stations/{id}` - Get station details with recent readings

### Water Readings
- `GET /api/readings` - Get water readings with filters
  - Query params: `station_id`, `days`, `limit`
- `GET /api/latest` - Latest reading for each station

### Alerts & Notifications
- `GET /api/alerts` - System alerts with filters
  - Query params: `station_id`, `severity`, `unread_only`, `limit`
- `POST /api/alerts/{id}/read` - Mark alert as read

### System Statistics
- `GET /api/stats` - Overall system statistics

## 🗄️ Database Schema

### Stations Table
```sql
- id (Primary Key)
- name (Station Name)
- location (Address)
- latitude/longitude (GPS Coordinates)
- state/district (Administrative Division)
- status (active/inactive/maintenance)
- created_at (Timestamp)
```

### Readings Table
```sql
- id (Primary Key)
- station_id (Foreign Key)
- date (Timestamp)
- water_level_m (Water Level in meters)
- temperature_c (Temperature in Celsius)
- rainfall_mm (Rainfall in millimeters)
- ph (pH Level)
- dissolved_oxygen_mg_l (DO in mg/L)
- depth_m (Depth to water in meters)
- quality (Good/Fair/Poor)
```

### Alerts Table
```sql
- id (Primary Key)
- station_id (Foreign Key)
- alert_type (drought/flood/quality/maintenance)
- severity (low/medium/high/critical)
- title (Alert Title)
- message (Alert Message)
- is_read (Boolean)
- created_at (Timestamp)
```

## 📁 Data Loading

### Load Sample Data
```bash
# Generate sample CSV files
python load_data.py --create-samples

# Load stations and readings
python load_data.py --stations sample_stations.csv --readings sample_readings.csv

# Generate alerts based on data
python load_data.py --generate-alerts
```

### Load Custom Data
```bash
# Load your own CSV files
python load_data.py --stations your_stations.csv --readings your_readings.csv
```

## 🛠️ Development

### Project Structure
```
backend/
├── app.py              # Main Flask application
├── models.py           # Database models (SQLAlchemy)
├── database.py         # Database utilities & initialization
├── load_data.py        # Data loading utilities
├── requirements.txt    # Python dependencies
├── .env               # Environment variables
└── README.md          # This file
```

### Environment Variables
```bash
DB_HOST=localhost
DB_PORT=5432
DB_NAME=aquavision_db
DB_USER=postgres
DB_PASSWORD=your_password

SECRET_KEY=your-secret-key
FLASK_DEBUG=True
PORT=5000
```

### Adding New Features

1. **Database Models**: Add to `models.py`
2. **API Routes**: Add to `app.py`
3. **Data Loading**: Add scripts to `load_data.py`

## 🔧 Configuration

### CORS Setup
The API is configured to accept requests from:
- `http://localhost:3000` (React development)
- `http://localhost:8080` (Flutter web)
- Other localhost ports

### Database Connection Pooling
- Pool pre-ping enabled
- Pool recycle: 300 seconds

## 📱 Flutter Integration

The backend is designed to work seamlessly with the AquaVision Flutter frontend:

1. **Station Data**: Provides station locations for map display
2. **Real-time Readings**: Water level data for charts and monitoring
3. **Alert System**: Push notifications for critical events
4. **Quality Metrics**: Water quality assessment data

## 🚨 Monitoring & Alerts

### Alert Types
- **Drought**: Critical low water levels
- **Flood**: Unusually high water levels
- **Quality**: Poor water quality indicators
- **Maintenance**: Scheduled or required maintenance

### Severity Levels
- **Critical**: Immediate action required
- **High**: Attention needed within 24 hours
- **Medium**: Monitor closely
- **Low**: Informational

## 🧪 Testing

```bash
# Test database connection
python -c "from database import test_database_connection; test_database_connection()"

# Test API endpoints
curl http://localhost:5000/api/stations
curl http://localhost:5000/api/latest
```

## 📈 Performance

### Optimizations
- Database indexing on frequently queried columns
- Connection pooling for database efficiency
- Pagination for large datasets
- Optimized queries with joins

### Scaling Considerations
- Redis caching for frequently accessed data
- Database read replicas for high load
- API rate limiting
- Background task processing

## 🔐 Security

### Current Features
- CORS protection
- SQL injection prevention (SQLAlchemy ORM)
- Environment-based configuration

### Future Enhancements
- JWT authentication
- API rate limiting
- Input validation middleware
- Audit logging

## 📚 API Documentation

### Response Format
```json
{
  "status": "success|error",
  "data": {},
  "message": "Optional message",
  "count": 0
}
```

### Error Handling
- HTTP status codes
- Descriptive error messages
- Structured error responses

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Submit pull request

## 📞 Support

For Smart India Hackathon 2024 - Team AquaVision
Contact: [Your Team Contact Information]

## 📄 License

MIT License - see LICENSE file for details