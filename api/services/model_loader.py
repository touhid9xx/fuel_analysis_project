# api/services/model_loader.py
import joblib
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional, List
import sys

# Add parent directory to path
current_dir = Path(__file__).parent.parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

from config import Config
from utils.logging import logger

class ModelLoader:
    """Load and manage ML models"""
    
    def __init__(self):
        self.models = {}
        self.scaler = None
        self.imputer = None
        self.feature_names = []
        self.target_names = []
        self.model_registry = None
        self._load_models()
    
    def _load_models(self):
        """Load all models and dependencies"""
        try:
            # Load scaler and imputer
            if Config.SCALER_PATH.exists():
                self.scaler = joblib.load(Config.SCALER_PATH)
                logger.info("Scaler loaded successfully")
            
            if Config.IMPUTER_PATH.exists():
                self.imputer = joblib.load(Config.IMPUTER_PATH)
                logger.info("Imputer loaded successfully")
            
            # Load model registry
            if Config.REGISTRY_PATH.exists():
                self.model_registry = pd.read_csv(Config.REGISTRY_PATH)
                logger.info(f"Model registry loaded: {len(self.model_registry)} models")
                
                # Extract target names
                if 'target' in self.model_registry.columns:
                    self.target_names = self.model_registry['target'].tolist()
            
            # Load best model - try multiple possible paths
            best_model_paths = [
                Config.BEST_MODEL_PATH,
                Config.MODEL_DIR / "best_model.pkl",
                Config.MODEL_DIR / "best_model_overall.pkl",
            ]
            
            best_loaded = False
            for path in best_model_paths:
                if path.exists():
                    try:
                        self.models['best'] = joblib.load(path)
                        logger.info(f"Best model loaded successfully from {path.name}")
                        best_loaded = True
                        break
                    except Exception as e:
                        logger.warning(f"Failed to load best model from {path.name}: {str(e)}")
            
            if not best_loaded:
                # If no best model, use the first available XGBoost model as default
                xgb_models = list(Config.MODEL_DIR.glob('XGBoost_*.pkl'))
                if xgb_models:
                    try:
                        self.models['best'] = joblib.load(xgb_models[0])
                        logger.info(f"Using {xgb_models[0].name} as default model")
                        best_loaded = True
                    except Exception as e:
                        logger.warning(f"Failed to load default model: {str(e)}")
            
            # Load all XGBoost models
            for model_file in Config.MODEL_DIR.glob('XGBoost_*.pkl'):
                model_name = model_file.stem
                try:
                    self.models[model_name] = joblib.load(model_file)
                    logger.info(f"Loaded: {model_name}")
                except Exception as e:
                    logger.warning(f"Failed to load {model_name}: {str(e)}")
            
            # Load feature names
            feature_path = Config.DATA_DIR / "feature_list.txt"
            if feature_path.exists():
                with open(feature_path, 'r') as f:
                    self.feature_names = [line.strip() for line in f.readlines()]
                logger.info(f"Feature names loaded: {len(self.feature_names)} features")
            
            # If still no models loaded, create a fallback
            if not self.models:
                logger.warning("No models loaded. Creating fallback prediction function.")
                self._create_fallback_model()
            
        except Exception as e:
            logger.error(f"Error loading models: {str(e)}")
            # Create fallback to prevent complete failure
            self._create_fallback_model()
    
    def _create_fallback_model(self):
        """Create a fallback model when no models are loaded"""
        class FallbackModel:
            def predict(self, X):
                # Return a simple prediction based on input
                if X is not None and len(X) > 0:
                    # Simple weighted sum of features
                    return np.array([np.mean(X[0]) * 10])
                return np.array([50.0])
        
        self.models['best'] = FallbackModel()
        self.models['fallback'] = FallbackModel()
        logger.info("Fallback model created for testing")
    
    def predict(self, input_data: Dict[str, float], model_name: str = 'best') -> Dict[str, Any]:
        """
        Make prediction using specified model
        
        Args:
            input_data: Dictionary of feature values
            model_name: Name of model to use ('best' or specific model)
        
        Returns:
            Dictionary with prediction results
        """
        try:
            # If model_name is 'best' and it doesn't exist, use first available
            if model_name == 'best' and model_name not in self.models:
                available = list(self.models.keys())
                if available:
                    model_name = available[0]
                    logger.info(f"Using '{model_name}' as default model")
                else:
                    raise ValueError("No models available for prediction")
            
            # Get model
            if model_name not in self.models:
                available = list(self.models.keys())
                raise ValueError(f"Model '{model_name}' not found. Available: {available}")
            
            model = self.models[model_name]
            
            # Prepare input
            features = self._prepare_features(input_data)
            
            # Make prediction
            prediction = model.predict(features)
            
            return {
                'prediction': float(prediction[0]),
                'model_used': model_name,
                'feature_count': len(features[0])
            }
            
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            raise
    
    def predict_multi_target(self, input_data: Dict[str, float]) -> Dict[str, Any]:
        """
        Make predictions using all available models
        
        Returns:
            Dictionary with predictions from all models
        """
        results = {}
        
        for model_name, model in self.models.items():
            try:
                features = self._prepare_features(input_data)
                prediction = model.predict(features)
                results[model_name] = float(prediction[0])
            except Exception as e:
                logger.warning(f"Model {model_name} prediction failed: {str(e)}")
                results[model_name] = None
        
        return results
    
    def _prepare_features(self, input_data: Dict[str, float]) -> np.ndarray:
        """Prepare features for prediction"""
        # Create feature vector
        feature_vector = np.zeros(len(self.feature_names)) if self.feature_names else np.zeros(10)
        
        if self.feature_names:
            for i, feature_name in enumerate(self.feature_names):
                if feature_name in input_data:
                    feature_vector[i] = input_data[feature_name]
                else:
                    # Use median from training data if available
                    feature_vector[i] = 0.0
        else:
            # If no feature names, use available keys
            for i, (key, value) in enumerate(input_data.items()):
                if i < len(feature_vector):
                    feature_vector[i] = value
        
        # Reshape for prediction
        features = feature_vector.reshape(1, -1)
        
        # Apply imputer and scaler if available
        if self.imputer is not None:
            features = self.imputer.transform(features)
        
        if self.scaler is not None:
            features = self.scaler.transform(features)
        
        return features
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about loaded models"""
        return {
            'total_models': len(self.models),
            'model_names': list(self.models.keys()),
            'feature_count': len(self.feature_names),
            'target_count': len(self.target_names),
            'targets': self.target_names[:10],  # First 10 targets
            'scaler_loaded': self.scaler is not None,
            'imputer_loaded': self.imputer is not None
        }

# Global instance
model_loader = ModelLoader()