#!/usr/bin/env python3
"""
Advanced ML Training Script for DFES Predictive Console
Uses real historical data with feature engineering and multiple algorithms
"""

import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.preprocessing import StandardScaler
import joblib
import matplotlib.pyplot as plt
import seaborn as sns

# Set paths
APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(APP_DIR, "data")
MODEL_DIR = os.path.join(APP_DIR, "model")
REAL_DATA_PATH = os.path.join(DATA_DIR, "real_training_data.csv")
SYNTHETIC_DATA_PATH = os.path.join(DATA_DIR, "training_sample.csv")

os.makedirs(MODEL_DIR, exist_ok=True)

def load_and_combine_data():
    """Load both real and synthetic data, combine them intelligently"""
    datasets = []
    
    # Load real historical data if available
    if os.path.exists(REAL_DATA_PATH):
        print("📊 Loading real historical data...")
        real_data = pd.read_csv(REAL_DATA_PATH)
        real_data['data_source'] = 'real'
        datasets.append(real_data)
        print(f"   Loaded {len(real_data)} real data points")
    
    # Load synthetic data as fallback
    if os.path.exists(SYNTHETIC_DATA_PATH):
        print("🔧 Loading synthetic training data...")
        synth_data = pd.read_csv(SYNTHETIC_DATA_PATH)
        synth_data['data_source'] = 'synthetic'
        datasets.append(synth_data)
        print(f"   Loaded {len(synth_data)} synthetic data points")
    
    if not datasets:
        raise FileNotFoundError("No training data found!")
    
    # Combine datasets
    combined_data = pd.concat(datasets, ignore_index=True)
    print(f"📈 Total dataset size: {len(combined_data)} records")
    
    return combined_data

def engineer_features(df):
    """Create advanced features for better ML performance"""
    print("⚙️ Engineering advanced features...")
    
    # Basic weather features
    df['temp_humidity_ratio'] = df['temperature'] / (df['humidity'] + 1)
    df['wind_temp_product'] = df['wind_speed'] * df['temperature']
    df['rainfall_binary'] = (df['rainfall'] > 0).astype(int)
    
    # Fire Weather Index (if available)
    if 'fire_weather_index' in df.columns:
        df['fwi_category'] = pd.cut(df['fire_weather_index'], 
                                  bins=[0, 25, 50, 75, 100], 
                                  labels=['Low', 'Moderate', 'High', 'Very High'])
    else:
        # Calculate approximate FWI
        df['fire_weather_index'] = (
            df['temperature'] * 0.4 + 
            (100 - df['humidity']) * 0.3 + 
            df['wind_speed'] * 0.3
        )
        df['fwi_category'] = pd.cut(df['fire_weather_index'], 
                                  bins=[0, 25, 50, 75, 100], 
                                  labels=['Low', 'Moderate', 'High', 'Very High'])
    
    # Vegetation moisture (if available)
    if 'vegetation_moisture' in df.columns:
        df['veg_moisture_binary'] = (df['vegetation_moisture'] < 0.2).astype(int)
    else:
        # Estimate based on temperature and humidity
        df['vegetation_moisture'] = 1 - (df['temperature'] / 50) + (df['humidity'] / 100)
        df['veg_moisture_binary'] = (df['vegetation_moisture'] < 0.2).astype(int)
    
    # Seasonal features
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'])
        df['month'] = df['date'].dt.month
        df['season'] = df['date'].dt.month.map({
            12: 'Summer', 1: 'Summer', 2: 'Summer',
            3: 'Autumn', 4: 'Autumn', 5: 'Autumn',
            6: 'Winter', 7: 'Winter', 8: 'Winter',
            9: 'Spring', 10: 'Spring', 11: 'Spring'
        })
        df['is_summer'] = (df['month'].isin([12, 1, 2])).astype(int)
    else:
        df['month'] = 1  # Default to January
        df['season'] = 'Summer'
        df['is_summer'] = 1
    
    # Risk combination features
    df['extreme_conditions'] = (
        (df['temperature'] > 40) & 
        (df['humidity'] < 20) & 
        (df['wind_speed'] > 30)
    ).astype(int)
    
    df['moderate_risk'] = (
        (df['temperature'] > 35) & 
        (df['humidity'] < 30) & 
 (df['wind_speed'] > 20)
    ).astype(int)
    
    print("   ✅ Feature engineering complete")
    return df

def prepare_features(df):
    """Prepare final feature set for ML training"""
    print("🎯 Preparing ML features...")
    
    # Select features for training
    feature_columns = [
        'temperature', 'humidity', 'wind_speed', 'rainfall',
        'temp_humidity_ratio', 'wind_temp_product', 'rainfall_binary',
        'fire_weather_index', 'veg_moisture_binary',
        'is_summer', 'extreme_conditions', 'moderate_risk'
    ]
    
    # Filter to only include available features
    available_features = [col for col in feature_columns if col in df.columns]
    print(f"   Using features: {available_features}")
    
    X = df[available_features].fillna(0)
    y = df['fire_occurred']
    
    # Handle categorical features
    categorical_features = ['fwi_category', 'season'] if 'fwi_category' in df.columns else []
    if categorical_features:
        for feature in categorical_features:
            if feature in df.columns:
                dummies = pd.get_dummies(df[feature], prefix=feature)
                X = pd.concat([X, dummies], axis=1)
    
    print(f"   Final feature count: {X.shape[1]}")
    print(f"   Target distribution: {y.value_counts().to_dict()}")
    
    return X, y, available_features

def train_models(X, y, feature_names):
    """Train multiple ML models and select the best one"""
    print("🤖 Training multiple ML models...")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Define models
    models = {
        'RandomForest': RandomForestClassifier(n_estimators=200, random_state=42),
        'GradientBoosting': GradientBoostingClassifier(random_state=42),
        'LogisticRegression': LogisticRegression(random_state=42, max_iter=1000),
        'SVM': SVC(random_state=42, probability=True)
    }
    
    # Train and evaluate each model
    results = {}
    for name, model in models.items():
        print(f"   Training {name}...")
        
        if name in ['LogisticRegression', 'SVM']:
            model.fit(X_train_scaled, y_train)
            y_pred = model.predict(X_test_scaled)
            y_pred_proba = model.predict_proba(X_test_scaled)[:, 1] if hasattr(model, 'predict_proba') else None
        else:
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            y_pred_proba = model.predict_proba(X_test)[:, 1]
        
        # Calculate metrics
        accuracy = (y_pred == y_test).mean()
        auc = roc_auc_score(y_test, y_pred_proba) if y_pred_proba is not None else 0
        
        results[name] = {
            'model': model,
            'accuracy': accuracy,
            'auc': auc,
            'predictions': y_pred,
            'probabilities': y_pred_proba
        }
        
        print(f"     Accuracy: {accuracy:.3f}, AUC: {auc:.3f}")
    
    # Select best model based on AUC
    best_model_name = max(results.keys(), key=lambda k: results[k]['auc'])
    best_model = results[best_model_name]['model']
    
    print(f"\n🏆 Best model: {best_model_name}")
    print(f"   Accuracy: {results[best_model_name]['accuracy']:.3f}")
    print(f"   AUC: {results[best_model_name]['auc']:.3f}")
    
    # Save best model and scaler
    model_path = os.path.join(MODEL_DIR, "advanced_fire_model.joblib")
    scaler_path = os.path.join(MODEL_DIR, "feature_scaler.joblib")
    
    joblib.dump(best_model, model_path)
    joblib.dump(scaler, scaler_path)
    
    print(f"   💾 Model saved to: {model_path}")
    print(f"   💾 Scaler saved to: {scaler_path}")
    
    # Detailed evaluation of best model
    print(f"\n📊 Detailed evaluation of {best_model_name}:")
    print(classification_report(y_test, results[best_model_name]['predictions']))
    
    # Save feature importance if available
    if hasattr(best_model, 'feature_importances_'):
        importance_df = pd.DataFrame({
            'feature': feature_names,
            'importance': best_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        importance_path = os.path.join(MODEL_DIR, "feature_importance.csv")
        importance_df.to_csv(importance_path, index=False)
        print(f"   💾 Feature importance saved to: {importance_path}")
        
        # Plot feature importance
        plt.figure(figsize=(10, 6))
        sns.barplot(data=importance_df.head(10), x='importance', y='feature')
        plt.title(f'Top 10 Feature Importance - {best_model_name}')
        plt.tight_layout()
        
        plot_path = os.path.join(MODEL_DIR, "feature_importance.png")
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        print(f"   📊 Feature importance plot saved to: {plot_path}")
    
    return best_model, scaler, results

def main():
    """Main training pipeline"""
    print("🚀 DFES Advanced Fire Prediction Model Training")
    print("=" * 50)
    
    try:
        # Load and combine data
        data = load_and_combine_data()
        
        # Engineer features
        data = engineer_features(data)
        
        # Prepare features for ML
        X, y, feature_names = prepare_features(data)
        
        # Train models
        best_model, scaler, results = train_models(X, y, feature_names)
        
        print("\n✅ Training complete!")
        print(f"📁 Models saved in: {MODEL_DIR}")
        print(f"🎯 Best model: {type(best_model).__name__}")
        
        # Print summary statistics
        print(f"\n📈 Dataset Summary:")
        print(f"   Total records: {len(data)}")
        print(f"   Fire incidents: {y.sum()}")
        print(f"   No fire: {len(y) - y.sum()}")
        print(f"   Fire rate: {y.mean():.1%}")
        
    except Exception as e:
        print(f"❌ Training failed: {str(e)}")
        raise

if __name__ == "__main__":
    main()




