"""Utility Helper Functions"""

import numpy as np
from ..config import COLOR_PALETTE


def print_banner(text, char='=', width=60):
    """Print formatted banner."""
    print(f'\n{char * width}')
    print(f'  {text}')
    print(f'{char * width}\n')


def print_sport_header(sport_name, emoji=None):
    """Print formatted sport section header."""
    if emoji:
        header = f'{emoji}  {sport_name}'
    else:
        header = sport_name
    
    bar = '─' * 58
    print(f'\n{bar}')
    print(f'  {header}')
    print(f'{bar}')


def print_results_summary(results, class_labels):
    """Print summary of model results."""
    for model_name, result in results.items():
        acc = result['accuracy'] * 100
        f1 = result['f1']
        cv_mean = result['cv_mean'] * 100
        cv_std = result['cv_std'] * 100
        
        print(f'  {model_name:<22}  Acc={acc:6.2f}%  '
              f'F1={f1:.4f}  CV={cv_mean:6.2f}%±{cv_std:5.2f}%')
    
    best_model_name = max(results.keys(), key=lambda k: results[k]['accuracy'])
    best_acc = results[best_model_name]['accuracy'] * 100
    print(f'\n  ★ BEST MODEL → {best_model_name}  ({best_acc:.2f}%)\n')


def normalize_feature(X, feature_idx):
    """Normalize a feature to [0, 1] range."""
    min_val = X[:, feature_idx].min()
    max_val = X[:, feature_idx].max()
    return (X[:, feature_idx] - min_val) / (max_val - min_val + 1e-8)


def get_color_palette():
    """Get predefined color palette."""
    return COLOR_PALETTE
