import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import joblib
import os
import json
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class GroundwaterPredictor:
    def __init__(self, data_path="datasets"):
        self.data_path = data_path
        self.models = {}
        self.scalers = {}
        self.encoders = {}
        self.feature_columns = []
        self.trained_models_path = "ml_models"
        
    def load_datasets(self):
        """Load all available datasets"""
        datasets = {}
        
        try:
            # DWLR Dataset 2023 - Main groundwater data
            if os.path.exists(f"{self.data_path}/DWLR_Dataset_2023.csv"):
                datasets['dwlr'] = pd.read_csv(f"{self.data_path}/DWLR_Dataset_2023.csv")
                print("✅ Loaded DWLR Dataset 2023")
                
            # Atal Jal Groundwater Level 2015-2022
            if os.path.exists(f"{self.data_path}/Atal_Jal_Disclosed_Ground_Water_Level-2015-2022.csv"):
                datasets['atal_jal'] = pd.read_csv(f"{self.data_path}/Atal_Jal_Disclosed_Ground_Water_Level-2015-2022.csv")
                print("✅ Loaded Atal Jal Groundwater Data")
                
            # Rainfall data 1901-2015
            if os.path.exists(f"{self.data_path}/rainfall in india 1901-2015.csv"):
                datasets['rainfall'] = pd.read_csv(f"{self.data_path}/rainfall in india 1901-2015.csv")
                print("✅ Loaded Rainfall Historical Data")
                
            # District wise rainfall normal
            if os.path.exists(f"{self.data_path}/district wise rainfall normal.csv"):
                datasets['rainfall_normal'] = pd.read_csv(f"{self.data_path}/district wise rainfall normal.csv")
                print("✅ Loaded District Rainfall Normal Data")
                
            # Soil data
            if os.path.exists(f"{self.data_path}/dataset_soilph_soilmoisture_temperature.xlsx"):
                datasets['soil'] = pd.read_excel(f"{self.data_path}/dataset_soilph_soilmoisture_temperature.xlsx")
                print("✅ Loaded Soil Data")
                
            # Training data
            if os.path.exists(f"{self.data_path}/train (1).csv"):
                datasets['train'] = pd.read_csv(f"{self.data_path}/train (1).csv")
                print("✅ Loaded Training Data")
                
            # Test data
            if os.path.exists(f"{self.data_path}/test (1).csv"):
                datasets['test'] = pd.read_csv(f"{self.data_path}/test (1).csv")
                print("✅ Loaded Test Data")
                
        except Exception as e:
            print(f"❌ Error loading datasets: {e}")
            
        return datasets
    
    def create_features(self, datasets):
        """Create comprehensive feature set for prediction"""
        features_df = pd.DataFrame()
        
        try:
            # Process DWLR data if available
            if 'dwlr' in datasets:
                dwlr = datasets['dwlr'].copy()
                print(f"DWLR columns: {dwlr.columns.tolist()}")
                
                # Create date features if date column exists
                date_col = None
                for col in dwlr.columns:
                    if any(date_word in col.lower() for date_word in ['date', 'time', 'month', 'year']):
                        date_col = col
                        break
                
                if date_col:
                    try:
                        dwlr[date_col] = pd.to_datetime(dwlr[date_col], errors='coerce')
                        dwlr['month'] = dwlr[date_col].dt.month
                        dwlr['year'] = dwlr[date_col].dt.year
                        dwlr['season'] = dwlr['month'].map(self._get_season)
                    except:
                        pass
                
                # Extract water level column
                water_level_col = None
                for col in dwlr.columns:
                    if any(water_word in col.lower() for water_word in ['water', 'level', 'depth', 'gwl']):
                        water_level_col = col
                        break
                
                if water_level_col:
                    dwlr['target_water_level'] = pd.to_numeric(dwlr[water_level_col], errors='coerce')
                
                features_df = dwlr.copy()
            
            # Add rainfall features
            if 'rainfall' in datasets:
                rainfall = datasets['rainfall'].copy()
                print(f"Rainfall columns: {rainfall.columns.tolist()}")
                
                # Calculate rainfall statistics
                if len(rainfall) > 0:
                    features_df['avg_annual_rainfall'] = rainfall.select_dtypes(include=[np.number]).mean(axis=1).iloc[0] if len(rainfall) > 0 else 1000
                    features_df['rainfall_variability'] = rainfall.select_dtypes(include=[np.number]).std(axis=1).iloc[0] if len(rainfall) > 0 else 200
            
            # Add soil features
            if 'soil' in datasets:
                soil = datasets['soil'].copy()
                print(f"Soil columns: {soil.columns.tolist()}")
                
                if len(soil) > 0:
                    # Use average soil properties
                    numeric_cols = soil.select_dtypes(include=[np.number]).columns
                    for col in numeric_cols:
                        if 'ph' in col.lower():
                            features_df['soil_ph'] = soil[col].mean()
                        elif 'moisture' in col.lower():
                            features_df['soil_moisture'] = soil[col].mean()
                        elif 'temp' in col.lower():
                            features_df['temperature'] = soil[col].mean()
            
            # Create synthetic features if data is limited
            if len(features_df) == 0:
                features_df = self._create_synthetic_features()
            
            # Add engineering features
            features_df = self._add_engineered_features(features_df)
            
            print(f"✅ Created feature set with {len(features_df)} rows and {len(features_df.columns)} columns")
            return features_df
            
        except Exception as e:
            print(f"❌ Error creating features: {e}")
            return self._create_synthetic_features()
    
    def _get_season(self, month):
        """Map month to season"""
        if month in [12, 1, 2]:
            return 'winter'
        elif month in [3, 4, 5]:
            return 'summer'
        elif month in [6, 7, 8, 9]:
            return 'monsoon'
        else:
            return 'post_monsoon'
    
    def _create_synthetic_features(self):
        """Create synthetic feature set for training"""
        np.random.seed(42)
        n_samples = 1000
        
        features_df = pd.DataFrame({
            'month': np.random.randint(1, 13, n_samples),
            'year': np.random.randint(2015, 2024, n_samples),
            'avg_annual_rainfall': np.random.normal(1000, 300, n_samples),
            'rainfall_variability': np.random.normal(200, 50, n_samples),
            'soil_ph': np.random.normal(7.0, 1.0, n_samples),
            'soil_moisture': np.random.normal(30, 10, n_samples),
            'temperature': np.random.normal(25, 5, n_samples),
            'latitude': np.random.uniform(8, 37, n_samples),  # India lat range
            'longitude': np.random.uniform(68, 97, n_samples), # India lng range
        })
        
        # Create realistic water level based on features
        features_df['target_water_level'] = (
            50 + 
            (features_df['avg_annual_rainfall'] - 1000) * 0.02 +
            (features_df['soil_moisture'] - 30) * 0.5 +
            np.random.normal(0, 5, n_samples)
        )
        
        features_df['season'] = features_df['month'].map(self._get_season)
        
        print("✅ Created synthetic feature set")
        return features_df
    
    def _add_engineered_features(self, df):
        """Add engineered features for better prediction"""
        try:
            # Rainfall intensity
            if 'avg_annual_rainfall' in df.columns:
                df['rainfall_intensity'] = df['avg_annual_rainfall'] / 365
            
            # Seasonal indicators
            if 'season' in df.columns:
                df['is_monsoon'] = (df['season'] == 'monsoon').astype(int)
                df['is_summer'] = (df['season'] == 'summer').astype(int)
                df['is_winter'] = (df['season'] == 'winter').astype(int)
            
            # Soil-climate interaction
            if 'soil_moisture' in df.columns and 'temperature' in df.columns:
                df['moisture_temp_ratio'] = df['soil_moisture'] / (df['temperature'] + 1)
            
            # Geographic features
            if 'latitude' in df.columns and 'longitude' in df.columns:
                df['geo_cluster'] = (df['latitude'] * df['longitude']) % 10
            
            return df
        except Exception as e:
            print(f"Warning: Error adding engineered features: {e}")
            return df
    
    def prepare_training_data(self, features_df):
        """Prepare data for training"""
        try:
            # Remove rows with missing target
            if 'target_water_level' not in features_df.columns:
                print("❌ No target water level column found")
                return None, None
            
            df_clean = features_df.dropna(subset=['target_water_level']).copy()
            
            if len(df_clean) < 10:
                print("❌ Insufficient data for training")
                return None, None
            
            # Select feature columns
            exclude_cols = ['target_water_level']
            feature_cols = [col for col in df_clean.columns if col not in exclude_cols]
            
            # Handle categorical columns
            categorical_cols = df_clean[feature_cols].select_dtypes(include=['object']).columns
            for col in categorical_cols:
                le = LabelEncoder()
                df_clean[col] = le.fit_transform(df_clean[col].astype(str))
                self.encoders[col] = le
            
            # Select only numeric columns
            numeric_cols = df_clean[feature_cols].select_dtypes(include=[np.number]).columns.tolist()
            
            X = df_clean[numeric_cols].fillna(df_clean[numeric_cols].mean())
            y = df_clean['target_water_level']
            
            self.feature_columns = numeric_cols
            
            print(f"✅ Prepared training data: {X.shape[0]} samples, {X.shape[1]} features")
            return X, y
            
        except Exception as e:
            print(f"❌ Error preparing training data: {e}")
            return None, None
    
    def train_models(self, X, y):
        """Train multiple ML models"""
        try:
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            self.scalers['standard'] = scaler
            
            # Define models
            models_to_train = {
                'random_forest': RandomForestRegressor(n_estimators=100, random_state=42),
                'gradient_boosting': GradientBoostingRegressor(n_estimators=100, random_state=42),
                'linear_regression': LinearRegression()
            }
            
            results = {}
            
            for name, model in models_to_train.items():
                print(f"Training {name}...")
                
                if name == 'linear_regression':
                    model.fit(X_train_scaled, y_train)
                    y_pred = model.predict(X_test_scaled)
                else:
                    model.fit(X_train, y_train)
                    y_pred = model.predict(X_test)
                
                # Evaluate
                mse = mean_squared_error(y_test, y_pred)
                rmse = np.sqrt(mse)
                mae = mean_absolute_error(y_test, y_pred)
                r2 = r2_score(y_test, y_pred)
                
                results[name] = {
                    'model': model,
                    'mse': mse,
                    'rmse': rmse,
                    'mae': mae,
                    'r2': r2
                }
                
                print(f"  RMSE: {rmse:.2f}, MAE: {mae:.2f}, R²: {r2:.3f}")
                
                # Save model
                model_path = f"{self.trained_models_path}/{name}_model.joblib"
                joblib.dump(model, model_path)
                
            # Select best model based on R²
            best_model_name = max(results.keys(), key=lambda x: results[x]['r2'])
            self.models['best'] = results[best_model_name]['model']
            
            print(f"✅ Best model: {best_model_name} (R²: {results[best_model_name]['r2']:.3f})")
            
            # Save model metadata
            self._save_model_metadata(results, best_model_name)
            
            return results
            
        except Exception as e:
            print(f"❌ Error training models: {e}")
            return None
    
    def _save_model_metadata(self, results, best_model_name):
        """Save model metadata"""
        try:
            metadata = {
                'best_model': best_model_name,
                'feature_columns': self.feature_columns,
                'training_date': datetime.now().isoformat(),
                'model_performance': {name: {k: v for k, v in result.items() if k != 'model'} 
                                    for name, result in results.items()}
            }
            
            with open(f"{self.trained_models_path}/model_metadata.json", 'w') as f:
                json.dump(metadata, f, indent=2)
                
            print("✅ Saved model metadata")
            
        except Exception as e:
            print(f"❌ Error saving metadata: {e}")
    
    def predict_water_level(self, features):
        """Predict water level for given features"""
        try:
            # Load best model if not in memory
            if 'best' not in self.models:
                self._load_best_model()
            
            if 'best' not in self.models:
                return None
                
            # Prepare features
            feature_array = np.array([features[col] if col in features else 0 
                                    for col in self.feature_columns]).reshape(1, -1)
            
            # Scale if needed (for linear regression)
            if hasattr(self.models['best'], 'coef_'):  # Linear model
                if 'standard' in self.scalers:
                    feature_array = self.scalers['standard'].transform(feature_array)
            
            prediction = self.models['best'].predict(feature_array)[0]
            return float(prediction)
            
        except Exception as e:
            print(f"❌ Error making prediction: {e}")
            return None
    
    def _load_best_model(self):
        """Load the best trained model"""
        try:
            metadata_path = f"{self.trained_models_path}/model_metadata.json"
            if os.path.exists(metadata_path):
                with open(metadata_path, 'r') as f:
                    metadata = json.load(f)
                
                best_model_name = metadata['best_model']
                self.feature_columns = metadata['feature_columns']
                
                model_path = f"{self.trained_models_path}/{best_model_name}_model.joblib"
                if os.path.exists(model_path):
                    self.models['best'] = joblib.load(model_path)
                    print(f"✅ Loaded best model: {best_model_name}")
                    
                # Load scaler if exists
                scaler_path = f"{self.trained_models_path}/standard_scaler.joblib"
                if os.path.exists(scaler_path):
                    self.scalers['standard'] = joblib.load(scaler_path)
                    
        except Exception as e:
            print(f"❌ Error loading model: {e}")
    
    def full_training_pipeline(self):
        """Complete training pipeline"""
        print("🚀 Starting ML Training Pipeline...")
        
        # Create models directory
        os.makedirs(self.trained_models_path, exist_ok=True)
        
        # Load datasets
        datasets = self.load_datasets()
        if not datasets:
            print("❌ No datasets loaded")
            return False
        
        # Create features
        features_df = self.create_features(datasets)
        if features_df is None or len(features_df) == 0:
            print("❌ No features created")
            return False
        
        # Prepare training data
        X, y = self.prepare_training_data(features_df)
        if X is None or y is None:
            print("❌ Failed to prepare training data")
            return False
        
        # Train models
        results = self.train_models(X, y)
        if results is None:
            print("❌ Training failed")
            return False
        
        print("🎉 ML Training Pipeline Completed Successfully!")
        return True

# Usage example
if __name__ == "__main__":
    predictor = GroundwaterPredictor()
    success = predictor.full_training_pipeline()
    
    if success:
        # Test prediction
        test_features = {
            'month': 7,  # July (monsoon)
            'year': 2024,
            'avg_annual_rainfall': 1200,
            'rainfall_variability': 180,
            'soil_ph': 6.8,
            'soil_moisture': 35,
            'temperature': 28,
            'latitude': 20.5,
            'longitude': 78.9
        }
        
        prediction = predictor.predict_water_level(test_features)
        if prediction:
            print(f"🔮 Predicted water level: {prediction:.2f} meters")