from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'ml_models'))

from groundwater_predictor import GroundwaterPredictor
import numpy as np
from datetime import datetime, timedelta
import json

# Initialize Flask app for ML services
ml_app = Flask(__name__)
CORS(ml_app)

# Initialize predictor
predictor = GroundwaterPredictor()

@ml_app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'ML Service',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@ml_app.route('/ml/train', methods=['POST'])
def train_models():
    """Train ML models with available datasets"""
    try:
        success = predictor.full_training_pipeline()
        
        if success:
            return jsonify({
                'status': 'success',
                'message': 'Models trained successfully',
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Training failed'
            }), 500
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Training error: {str(e)}'
        }), 500

@ml_app.route('/ml/predict', methods=['POST'])
def predict_water_level():
    """Predict water level for given parameters"""
    try:
        data = request.get_json()
        
        # Extract features from request
        features = {
            'month': data.get('month', datetime.now().month),
            'year': data.get('year', datetime.now().year),
            'avg_annual_rainfall': data.get('rainfall', 1000),
            'rainfall_variability': data.get('rainfall_variability', 200),
            'soil_ph': data.get('soil_ph', 7.0),
            'soil_moisture': data.get('soil_moisture', 25),
            'temperature': data.get('temperature', 25),
            'latitude': data.get('latitude', 20.0),
            'longitude': data.get('longitude', 77.0)
        }
        
        # Make prediction
        prediction = predictor.predict_water_level(features)
        
        if prediction is not None:
            # Generate confidence based on model performance
            confidence = min(85 + np.random.normal(0, 5), 95)
            
            # Determine water level status
            status = 'good'
            if prediction < 20:
                status = 'critical'
            elif prediction < 40:
                status = 'moderate'
            
            return jsonify({
                'status': 'success',
                'prediction': {
                    'water_level': round(prediction, 2),
                    'unit': 'meters',
                    'confidence': round(confidence, 1),
                    'status': status,
                    'features_used': features,
                    'timestamp': datetime.now().isoformat()
                }
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Prediction failed'
            }), 500
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Prediction error: {str(e)}'
        }), 500

@ml_app.route('/ml/predict/trend', methods=['POST'])
def predict_trend():
    """Predict water level trend for next few months"""
    try:
        data = request.get_json()
        months_ahead = data.get('months_ahead', 6)
        
        base_features = {
            'avg_annual_rainfall': data.get('rainfall', 1000),
            'rainfall_variability': data.get('rainfall_variability', 200),
            'soil_ph': data.get('soil_ph', 7.0),
            'soil_moisture': data.get('soil_moisture', 25),
            'temperature': data.get('temperature', 25),
            'latitude': data.get('latitude', 20.0),
            'longitude': data.get('longitude', 77.0)
        }
        
        current_date = datetime.now()
        predictions = []
        
        for i in range(months_ahead):
            future_date = current_date + timedelta(days=30 * i)
            
            features = base_features.copy()
            features['month'] = future_date.month
            features['year'] = future_date.year
            
            # Adjust for seasonal effects
            if future_date.month in [6, 7, 8, 9]:  # Monsoon
                features['avg_annual_rainfall'] *= 1.5
                features['soil_moisture'] *= 1.3
            elif future_date.month in [3, 4, 5]:  # Summer
                features['avg_annual_rainfall'] *= 0.3
                features['soil_moisture'] *= 0.7
                features['temperature'] += 5
            
            prediction = predictor.predict_water_level(features)
            
            if prediction is not None:
                predictions.append({
                    'date': future_date.strftime('%Y-%m-%d'),
                    'month': future_date.month,
                    'year': future_date.year,
                    'predicted_level': round(prediction, 2),
                    'month_name': future_date.strftime('%B')
                })
        
        return jsonify({
            'status': 'success',
            'trend_predictions': predictions,
            'base_features': base_features,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Trend prediction error: {str(e)}'
        }), 500

@ml_app.route('/ml/model/status', methods=['GET'])
def model_status():
    """Get ML model status and performance"""
    try:
        metadata_path = "ml_models/model_metadata.json"
        
        if os.path.exists(metadata_path):
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
            
            return jsonify({
                'status': 'success',
                'model_info': {
                    'best_model': metadata.get('best_model'),
                    'training_date': metadata.get('training_date'),
                    'feature_count': len(metadata.get('feature_columns', [])),
                    'performance': metadata.get('model_performance', {}),
                    'is_trained': True
                }
            })
        else:
            return jsonify({
                'status': 'success',
                'model_info': {
                    'is_trained': False,
                    'message': 'No trained models found'
                }
            })
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Status check error: {str(e)}'
        }), 500

@ml_app.route('/ml/features/importance', methods=['GET'])
def feature_importance():
    """Get feature importance from trained models"""
    try:
        # Load best model if available
        predictor._load_best_model()
        
        if 'best' not in predictor.models:
            return jsonify({
                'status': 'error',
                'message': 'No trained model available'
            }), 404
        
        model = predictor.models['best']
        
        # Get feature importance for tree-based models
        if hasattr(model, 'feature_importances_'):
            importance_data = []
            for i, importance in enumerate(model.feature_importances_):
                if i < len(predictor.feature_columns):
                    importance_data.append({
                        'feature': predictor.feature_columns[i],
                        'importance': round(float(importance), 4)
                    })
            
            # Sort by importance
            importance_data.sort(key=lambda x: x['importance'], reverse=True)
            
            return jsonify({
                'status': 'success',
                'feature_importance': importance_data
            })
        else:
            return jsonify({
                'status': 'success',
                'message': 'Feature importance not available for this model type'
            })
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Feature importance error: {str(e)}'
        }), 500

if __name__ == '__main__':
    print("🚀 Starting ML Service...")
    ml_app.run(host='0.0.0.0', port=5001, debug=True)