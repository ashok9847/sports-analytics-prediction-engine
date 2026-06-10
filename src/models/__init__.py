"""Model Training Module with Optimizations"""

import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix

from ..config import (MODEL_PARAMS, CV_SPLITTER, TEST_SIZE, RANDOM_SEED)


class ModelTrainer:
    """Train and evaluate multiple ML models for sports prediction."""
    
    def __init__(self):
        """Initialize trainer with optimized model parameters."""
        self.scaler = StandardScaler()
        self.results = {}
    
    def prepare_data(self, X, y):
        """Split and scale data appropriately for each model."""
        # Stratified split for balanced classes
        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size=TEST_SIZE,
            random_state=RANDOM_SEED,
            stratify=y
        )
        
        # Scale training data
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        return X_train, X_test, y_train, y_test, X_train_scaled, X_test_scaled
    
    def train_models(self, X, y):
        """
        Train all models and evaluate performance.
        
        Args:
            X (np.array): Features
            y (np.array): Labels
            
        Returns:
            dict: Results for each model with metrics and predictions
        """
        X_train, X_test, y_train, y_test, X_train_scaled, X_test_scaled = self.prepare_data(X, y)
        
        results = {}
        
        # Create fresh models for each training call
        models = {
            'Deep Neural Network': MLPClassifier(**MODEL_PARAMS['Deep Neural Network']),
            'Random Forest': RandomForestClassifier(**MODEL_PARAMS['Random Forest']),
            'XGBoost (HistGBM)': HistGradientBoostingClassifier(**MODEL_PARAMS['XGBoost (HistGBM)']),
        }
        
        for model_name, model in models.items():
            # Use scaled data for Neural Network to converge properly
            if model_name == 'Deep Neural Network':
                X_train_use = X_train_scaled
                X_test_use = X_test_scaled
            else:
                X_train_use = X_train
                X_test_use = X_test
            
            # Train model
            model.fit(X_train_use, y_train)
            
            # Make predictions
            y_pred = model.predict(X_test_use)
            
            # Calculate metrics
            accuracy = accuracy_score(y_test, y_pred)
            f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
            
            # Cross-validation
            cv_scores = cross_val_score(
                model, X_train_use, y_train,
                cv=CV_SPLITTER,
                scoring='accuracy'
            )
            
            # Store results
            results[model_name] = {
                'model': model,
                'accuracy': accuracy,
                'f1': f1,
                'cv_mean': cv_scores.mean(),
                'cv_std': cv_scores.std(),
                'predictions': y_pred,
                'y_test': y_test,
                'X_test': X_test_use,
                'cv_scores': cv_scores,
                'confusion_matrix': confusion_matrix(y_test, y_pred)
            }
        
        self.results = results
        return results
    
    def get_best_model(self, results=None):
        """Get best model by accuracy."""
        if results is None:
            results = self.results
        
        if not results:
            return None
        
        return max(results.keys(), key=lambda k: results[k]['accuracy'])
    
    def print_detailed_results(self, results, class_labels, model_name):
        """Print detailed classification report for a model."""
        result = results[model_name]
        print(f"\n{'='*60}")
        print(f"  {model_name.upper()}")
        print(f"{'='*60}")
        print(f"  Accuracy: {result['accuracy']*100:.2f}%")
        print(f"  F1-Score (weighted): {result['f1']:.4f}")
        print(f"  CV Score: {result['cv_mean']*100:.2f}% ± {result['cv_std']*100:.2f}%")
        print(f"\n{classification_report(result['y_test'], result['predictions'], target_names=class_labels)}")
        return result
