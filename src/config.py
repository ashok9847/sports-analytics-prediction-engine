"""Configuration & Constants"""

import numpy as np
from sklearn.model_selection import StratifiedKFold

# ═══════════════════════════════════════════════════════════════════════════
# RANDOM SEED & REPRODUCIBILITY
# ═══════════════════════════════════════════════════════════════════════════
RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)

# ═══════════════════════════════════════════════════════════════════════════
# STYLING & COLORS
# ═══════════════════════════════════════════════════════════════════════════
COLOR_PALETTE = ['#1a3a5c', '#c8391a', '#c9973f', '#3a5068', '#2d6a4f']

# ═══════════════════════════════════════════════════════════════════════════
# CROSS-VALIDATION STRATEGY
# ═══════════════════════════════════════════════════════════════════════════
CV_SPLITTER = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)

# ═══════════════════════════════════════════════════════════════════════════
# MODEL HYPERPARAMETERS (Optimized for Best Accuracy)
# ═══════════════════════════════════════════════════════════════════════════
MODEL_PARAMS = {
    'Deep Neural Network': {
        'hidden_layer_sizes': (128, 64, 32),
        'activation': 'relu',
        'solver': 'adam',
        'alpha': 0.0001,
        'batch_size': 'auto',
        'learning_rate': 'adaptive',
        'max_iter': 500,
        'early_stopping': True,
        'random_state': RANDOM_SEED,
    },
    'Random Forest': {
        'n_estimators': 300,
        'max_depth': 20,
        'min_samples_split': 2,
        'min_samples_leaf': 1,
        'max_features': 'sqrt',
        'class_weight': 'balanced',
        'random_state': RANDOM_SEED,
        'n_jobs': -1,
    },
    'XGBoost (HistGBM)': {
        'max_iter': 250,
        'learning_rate': 0.08,
        'max_depth': 10,
        'min_samples_leaf': 2,
        'l2_regularization': 0.1,
        'random_state': RANDOM_SEED,
    }
}

# ═══════════════════════════════════════════════════════════════════════════
# DATA SPLIT RATIO
# ═══════════════════════════════════════════════════════════════════════════
TEST_SIZE = 0.20
TRAIN_SIZE = 1 - TEST_SIZE

# ═══════════════════════════════════════════════════════════════════════════
# VISUALIZATION PATHS
# ═══════════════════════════════════════════════════════════════════════════
CHART_OUTPUT_DIR = 'charts'
