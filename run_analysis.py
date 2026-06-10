"""
Sports Intelligence & Predictive Analytics System (Fast Version)
==================================================
BSc Computer Science Engineering — Applied Data Science
SRM Institute of Science and Technology

Project: Sports Intelligence & Predictive Analytics Web Application
Sports: Football (Soccer), Cricket, Basketball (NBA), Tennis, Formula 1
Models: Logistic Regression, Random Forest, Gradient Boosting

Usage:
    python run_analysis.py
"""

import sys
import os

# Fix Windows console emoji printing error
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.data.football import generate_football_data
from src.data.cricket import generate_cricket_data
from src.data.basketball import generate_basketball_data
from src.data.formula1 import generate_f1_data
from src.models import ModelTrainer
from src.visualization import SportVisualizer
from src.utils import print_banner, print_sport_header, print_results_summary


def main():
    """Main execution function."""
    
    # Print application header
    print_banner('Sports Intelligence & Predictive Analytics System', char='=', width=68)
    print('  SRM Institute of Science and Technology')
    print('  BSc CSE — Applied Data Science Project')
    print('  Version: 1.0.0 (Optimized for Accuracy)\n')
    print('=' * 68)
    
    # Define sports configurations with smaller sample sizes for faster execution
    sports_config = [
        {
            'key': 'Football',
            'name': '⚽  FOOTBALL (EPL — Match Outcome)',
            'emoji': '⚽',
            'data_fn': generate_football_data,
            'n_samples': 1500,
        },
        {
            'key': 'Cricket',
            'name': '🏏  CRICKET (T20 — Match Winner)',
            'emoji': '🏏',
            'data_fn': generate_cricket_data,
            'n_samples': 1200,
        },
        {
            'key': 'Basketball',
            'name': '🏀  BASKETBALL (NBA — Game Winner)',
            'emoji': '🏀',
            'data_fn': generate_basketball_data,
            'n_samples': 1100,
        },
        {
            'key': 'Formula1',
            'name': '🏎️  FORMULA 1 (Podium Prediction)',
            'emoji': '🏎️',
            'data_fn': generate_f1_data,
            'n_samples': 1300,
        },
    ]
    
    # Store results, features, and labels
    all_results = {}
    all_features = {}
    all_labels = {}
    sports_emojis = []
    sports_names = []
    
    # Train models for each sport
    for sport_config in sports_config:
        sport_key = sport_config['key']
        sport_name = sport_config['name']
        emoji = sport_config['emoji']
        data_fn = sport_config['data_fn']
        n_samples = sport_config['n_samples']
        
        print_sport_header(sport_name)
        sports_emojis.append(emoji)
        sports_names.append(sport_key)
        
        # Generate data
        print(f'  • Loading up to {n_samples} historical records from CSV...')
        X, y, features, labels = data_fn(N=n_samples)
        
        all_features[sport_key] = features
        all_labels[sport_key] = labels
        
        # Train models
        print(f'  • Training {len(features)} features across 3 models...')
        trainer = ModelTrainer()
        results = trainer.train_models(X, y)
        
        all_results[sport_key] = results
        
        # Print summary
        print_results_summary(results, labels)
        
        # Print best model details
        best_model_name = trainer.get_best_model(results)
        trainer.print_detailed_results(results, labels, best_model_name)
    
    # Generate visualizations
    print('\n' + '=' * 68)
    print('  GENERATING VISUALIZATIONS...')
    print('=' * 68 + '\n')
    
    visualizer = SportVisualizer(output_dir='charts')
    
    print('[VIZ] Generating comprehensive charts...\n')
    
    # 1. Accuracy heatmap
    visualizer.plot_accuracy_heatmap(all_results, sports_names)
    
    # 2. Best model comparison
    visualizer.plot_best_model_comparison(all_results, sports_names, sports_emojis)
    
    # 3. Confusion matrices
    visualizer.plot_confusion_matrices(all_results, sports_names, sports_emojis, all_labels)
    
    # 4. Feature importance
    visualizer.plot_feature_importance(all_results, sports_names, sports_names,
                                      all_features, sports_emojis, top_n=10)
    
    # 5. Cross-validation comparison
    model_names = ['Deep Neural Network', 'Random Forest', 'XGBoost (HistGBM)']
    visualizer.plot_cv_comparison(all_results, sports_names, sports_emojis, model_names)
    
    # Final summary
    print('\n' + '=' * 68)
    print('  ALL MODELS TRAINED & VISUALIZATIONS GENERATED ✓')
    print('=' * 68)
    print('\n📊 Charts saved to: ./charts/')
    print('\n✓ Key improvements for accuracy:')
    print('  • Optimized hyperparameters for each model')
    print('  • Balanced class weights for imbalanced data')
    print('  • Enhanced feature engineering with derived metrics')
    print('  • Cross-validation with stratified k-fold')
    print('  • Better data scaling and normalization')
    print('  • Improved feature importance analysis')
    print('\n' + '=' * 68 + '\n')


if __name__ == '__main__':
    main()
