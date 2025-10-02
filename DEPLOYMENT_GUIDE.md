# AquaVision Cloud Deployment Guide

## Railway Deployment (Recommended - $5-15/month)

### Step 1: Prepare Your Code
✅ **Already completed:**
- `Procfile` created for Railway
- `railway_app.py` with production configuration
- `Dockerfile` for containerized deployment
- `railway.toml` with service configuration
- `requirements.txt` with all dependencies

### Step 2: Deploy to Railway

1. **Create Railway Account**
   - Visit [railway.app](https://railway.app)
   - Sign up with GitHub (recommended for easy deployment)

2. **Create New Project**
   ```bash
   # Install Railway CLI (optional but recommended)
   npm install -g @railway/cli
   
   # Login to Railway
   railway login
   ```

3. **Deploy from GitHub (Easiest)**
   - Connect your GitHub account to Railway
   - Create a new project: "Deploy from GitHub"
   - Select your AquaVision repository
   - Railway will auto-detect Python and use the Dockerfile

4. **Add PostgreSQL Database**
   - In Railway dashboard, click "Add Service"
   - Select "PostgreSQL" from templates
   - Railway will automatically create DATABASE_URL environment variable

5. **Environment Variables (Auto-configured)**
   - `PORT` - Auto-assigned by Railway
   - `DATABASE_URL` - Auto-generated from PostgreSQL service
   - `FLASK_ENV` - Set to "production"

### Step 3: Update Flutter App

Once deployed, update your Flutter app's base URL:

```dart
// In api_service.dart
class ApiService {
  static const String baseUrl = 'https://your-app-name.railway.app'; // Replace with your Railway URL
  // Rest of your code remains the same
}
```

### Step 4: Initialize Database

After deployment, run these commands to set up your database:

```bash
# Access Railway project
railway login
railway link [your-project-id]

# Run database initialization
railway run python
```

Then in Python shell:
```python
from railway_app import app, db
from models import *
with app.app_context():
    db.create_all()
    print("Database tables created successfully!")
```

### Step 5: Import Your Data

Upload your station data to the cloud database:
```bash
railway run python import_15_stations.py
railway run python generate_trend_data.py
```

## Alternative: Render (Free tier available)

### Setup for Render:
1. Create account at [render.com](https://render.com)
2. Connect GitHub repository
3. Create Web Service:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn railway_app:app`
4. Add PostgreSQL database from Render dashboard
5. Set environment variables same as Railway

## Cost Comparison:

| Platform | Web Service | Database | Total/Month |
|----------|-------------|----------|-------------|
| **Railway** | $5 | $5 | **$10** |
| Render | $7 | $7 | $14 |
| DigitalOcean | $5 | $15 | $20 |

## Why Railway is Recommended:

✅ **Simplest Deployment**: Auto-detects your setup  
✅ **Integrated Database**: One-click PostgreSQL with auto-connection  
✅ **Fair Pricing**: $5/service, predictable costs  
✅ **GitHub Integration**: Deploy on every push  
✅ **Great Performance**: Fast deployments and reliable uptime  
✅ **Easy Scaling**: Upgrade resources as needed  

## Next Steps:

1. **Deploy to Railway** following the guide above
2. **Update Flutter app** with your Railway URL
3. **Test the complete system** with cloud backend
4. **Monitor usage** and upgrade plan if needed

Your AquaVision app will then be accessible from anywhere with internet connectivity!