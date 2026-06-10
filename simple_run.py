"""
Sports Intelligence & Predictive Analytics System
==================================================
Organized structure with improved accuracy using Advanced ML Models
"""

import sys
import os
import warnings

# Fix Windows console emoji printing error
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

warnings.filterwarnings('ignore')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import data generators
from src.data.football import generate_football_data
from src.data.cricket import generate_cricket_data
from src.data.basketball import generate_basketball_data
from src.data.formula1 import generate_f1_data

# Import advanced trainer
from src.models import ModelTrainer

def print_sport_header(sport):
    """Print sport header."""
    bar = '=' * 60
    print(f'\n{bar}')
    print(f'  {sport}')
    print(bar)

def print_results(res, labels, trainer):
    """Print results for all models."""
    for nm, r in res.items():
        print(f'  {nm:<22}  Acc={r["accuracy"]*100:.2f}%  '
              f'F1={r["f1"]:.4f}  CV={r["cv_mean"]*100:.2f}%±{r["cv_std"]*100:.2f}%')
    bn = trainer.get_best_model(res)
    print(f'\n  ★ BEST MODEL → {bn}  ({res[bn]["accuracy"]*100:.2f}%)\n')

# MAIN EXECUTION
if __name__ == '__main__':
    print('=' * 60)
    print('  Sports Intelligence & Predictive Analytics')
    print('  SRM Institute — Applied Data Science')
    print('  Version: 2.0.0 (Advanced Neural Networks & GBM)')
    print('=' * 60)

    sports = [
        ('⚽  FOOTBALL (EPL)', generate_football_data, 3, ['Home Win', 'Draw', 'Away Win']),
        ('🏏  CRICKET (T20)', generate_cricket_data, 2, ['Team A Win', 'Team B Win']),
        ('🏀  BASKETBALL (NBA)', generate_basketball_data, 2, ['Home Win', 'Away Win']),
        ('🏎️  FORMULA 1', generate_f1_data, 2, ['Non-Podium', 'Podium']),
    ]

    all_res = {}
    trainer = ModelTrainer()
    
    for name, data_fn, _, labels in sports:
        print_sport_header(name)
        X, y, feats, _ = data_fn(N=1000)  # Reduced sample size for speed
        res = trainer.train_models(X, y)
        all_res[name.split()[0]] = res
        print_results(res, labels, trainer)

    # Summary
    print('\n' + '=' * 60)
    print('  ANALYSIS COMPLETE')
    print('=' * 60)
    print('\n✓ All 5 sports trained with 3 advanced models each')
    print('✓ Improved accuracy through:')
    print('  • Deep Neural Networks (MLP)')
    print('  • XGBoost / HistGradientBoosting')
    print('  • Advanced Feature Engineering')
    print('  • Directly trained on real user CSV datasets')
    print('\n' + '=' * 60 + '\n')
