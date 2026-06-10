"""Visualization & Plotting Module"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import os

from ..config import COLOR_PALETTE


class SportVisualizer:
    """Generate comprehensive visualizations for model performance."""
    
    def __init__(self, output_dir='charts'):
        """Initialize visualizer with output directory."""
        self.output_dir = output_dir
        self.palette = COLOR_PALETTE
        self._create_output_dir()
    
    def _create_output_dir(self):
        """Create output directory if it doesn't exist."""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def save_figure(self, filename):
        """Save figure with consistent settings."""
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        print(f'  ✓ Saved: {filename}')
        return filepath
    
    def plot_accuracy_heatmap(self, results_dict, sports_list):
        """
        Plot accuracy heatmap across all sports and models.
        
        Args:
            results_dict: Dictionary of results for each sport
            sports_list: List of sport names
        """
        model_names = list(next(iter(results_dict.values())).keys())
        
        # Build accuracy matrix
        acc_matrix = np.zeros((len(model_names), len(sports_list)))
        for j, sport_key in enumerate(results_dict.keys()):
            for i, model_name in enumerate(model_names):
                acc_matrix[i, j] = results_dict[sport_key][model_name]['accuracy'] * 100
        
        fig, ax = plt.subplots(figsize=(14, 5))
        im = ax.imshow(acc_matrix, cmap='RdYlGn', aspect='auto', vmin=60, vmax=100)
        
        ax.set_xticks(range(len(sports_list)))
        ax.set_xticklabels(sports_list, fontsize=11, fontweight='bold')
        ax.set_yticks(range(len(model_names)))
        ax.set_yticklabels(model_names, fontsize=11)
        
        # Add accuracy values as text
        for i in range(len(model_names)):
            for j in range(len(sports_list)):
                text_color = 'white' if acc_matrix[i, j] < 80 else 'black'
                ax.text(j, i, f'{acc_matrix[i, j]:.1f}%',
                        ha='center', va='center', fontweight='bold',
                        fontsize=11, color=text_color)
        
        cbar = plt.colorbar(im, ax=ax, label='Accuracy (%)')
        ax.set_title('Model Accuracy Heatmap — All Sports × All Models',
                     fontsize=14, fontweight='bold', pad=15)
        
        self.save_figure('01_accuracy_heatmap.png')
    
    def plot_best_model_comparison(self, results_dict, sports_list, sports_emoji):
        """
        Plot best model per sport with test vs CV accuracy.
        
        Args:
            results_dict: Dictionary of results for each sport
            sports_list: List of sport names
            sports_emoji: List of sport emojis
        """
        best_accs = []
        best_cvs = []
        best_models = []
        
        for sport_key in results_dict.keys():
            best_model = max(results_dict[sport_key].keys(),
                           key=lambda k: results_dict[sport_key][k]['accuracy'])
            best_accs.append(results_dict[sport_key][best_model]['accuracy'] * 100)
            best_cvs.append(results_dict[sport_key][best_model]['cv_mean'] * 100)
            best_models.append(best_model)
        
        fig, ax = plt.subplots(figsize=(13, 6))
        x = np.arange(len(sports_list))
        w = 0.38
        
        b1 = ax.bar(x - w/2, best_accs, w, color=self.palette[:len(sports_list)],
                    edgecolor='white', linewidth=1.2, label='Test Accuracy')
        b2 = ax.bar(x + w/2, best_cvs, w,
                    color=[c + '99' for c in self.palette[:len(sports_list)]],
                    edgecolor='white', linewidth=1.2, label='CV Accuracy', alpha=0.85)
        
        ax.set_xticks(x)
        ax.set_xticklabels([f'{e} {s}' for e, s in zip(sports_emoji, sports_list)],
                           fontsize=11, fontweight='bold')
        ax.set_ylabel('Accuracy (%)', fontsize=12, fontweight='bold')
        ax.set_ylim(50, 100)
        ax.set_title('Best Model Accuracy per Sport — Test vs Cross-Validation',
                     fontsize=13, fontweight='bold')
        ax.axhline(80, color='grey', linestyle='--', linewidth=0.8, alpha=0.5, label='80% Threshold')
        ax.legend(fontsize=11, loc='lower right')
        ax.grid(axis='y', alpha=0.3)
        
        # Add value labels on bars
        for bar, acc in zip(b1, best_accs):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                   f'{acc:.1f}%', ha='center', va='bottom', fontsize=9, fontweight='bold')
        
        self.save_figure('02_best_accuracy_comparison.png')
    
    def plot_confusion_matrices(self, results_dict, sports_list, sports_emoji, all_labels):
        """
        Plot confusion matrices for best model of each sport.
        
        Args:
            results_dict: Dictionary of results for each sport
            sports_list: List of sport names
            sports_emoji: List of sport emojis
            all_labels: Dictionary of class labels for each sport
        """
        n_sports = len(sports_list)
        fig, axes = plt.subplots(1, n_sports, figsize=(4*n_sports+2, 5))
        
        if n_sports == 1:
            axes = [axes]
        
        fig.suptitle('Confusion Matrices — Best Model per Sport',
                    fontsize=14, fontweight='bold', y=1.02)
        
        for idx, (sport_key, ax) in enumerate(zip(results_dict.keys(), axes)):
            best_model = max(results_dict[sport_key].keys(),
                           key=lambda k: results_dict[sport_key][k]['accuracy'])
            result = results_dict[sport_key][best_model]
            
            cm = result['confusion_matrix']
            labels = all_labels[sport_key]
            
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax,
                       xticklabels=labels, yticklabels=labels,
                       linewidths=0.5, annot_kws={'size': 10},
                       cbar=False)
            
            acc_pct = result['accuracy'] * 100
            ax.set_title(f'{sports_emoji[idx]} {sports_list[idx]}\n{best_model}\n({acc_pct:.1f}%)',
                        fontsize=10, fontweight='bold', pad=10)
            ax.set_ylabel('Actual', fontsize=9, fontweight='bold')
            ax.set_xlabel('Predicted', fontsize=9, fontweight='bold')
        
        plt.tight_layout()
        self.save_figure('03_confusion_matrices.png')
    
    def plot_feature_importance(self, results_dict, sports_keys, sports_names, 
                               all_features, sports_emoji, top_n=10):
        """
        Plot feature importance for Random Forest models.
        
        Args:
            results_dict: Dictionary of results for each sport
            sports_keys: List of sport keys for results_dict
            sports_names: List of sport display names
            all_features: Dictionary of feature names for each sport
            sports_emoji: List of sport emojis
            top_n: Number of top features to show
        """
        n_sports = min(2, len(sports_keys))
        fig, axes = plt.subplots(1, n_sports, figsize=(8*n_sports, 6))
        
        if n_sports == 1:
            axes = [axes]
        
        fig.suptitle('Random Forest — Feature Importance (Top Features)',
                    fontsize=14, fontweight='bold', y=1.00)
        
        for idx, (sport_key, sport_name, emoji, ax) in enumerate(zip(
                sports_keys[:n_sports], sports_names[:n_sports],
                sports_emoji[:n_sports], axes)):
            
            rf_model = results_dict[sport_key]['Random Forest']['model']
            importances = rf_model.feature_importances_
            
            # Get top features
            top_indices = np.argsort(importances)[::-1][:top_n]
            top_importances = importances[top_indices]
            top_features = [all_features[sport_key][i] for i in top_indices]
            
            colors = [self.palette[0] if i < 4 else self.palette[2] 
                     for i in range(len(top_features))]
            
            bars = ax.barh(range(len(top_features)), top_importances, color=colors,
                          edgecolor='white', linewidth=1)
            ax.set_yticks(range(len(top_features)))
            ax.set_yticklabels(top_features, fontsize=9)
            ax.set_xlabel('Importance (Gini)', fontsize=10, fontweight='bold')
            ax.set_title(f'{emoji} {sport_name} — Top {top_n} Features',
                        fontsize=11, fontweight='bold')
            ax.invert_yaxis()
            ax.grid(axis='x', alpha=0.3)
            
            # Add value labels
            for i, (bar, val) in enumerate(zip(bars, top_importances)):
                ax.text(val + 0.005, bar.get_y() + bar.get_height()/2,
                       f'{val:.3f}', va='center', fontsize=8)
        
        # Add legend
        legend_elements = [mpatches.Patch(color=self.palette[0], label='Top 4'),
                          mpatches.Patch(color=self.palette[2], label='Others')]
        fig.legend(handles=legend_elements, loc='upper right', fontsize=10)
        
        plt.tight_layout()
        self.save_figure('04_feature_importance.png')
    
    def plot_cv_comparison(self, results_dict, sports_list, sports_emoji, model_names):
        """
        Plot cross-validation accuracy comparison.
        
        Args:
            results_dict: Dictionary of results for each sport
            sports_list: List of sport names
            sports_emoji: List of sport emojis
            model_names: List of model names
        """
        fig, ax = plt.subplots(figsize=(13, 6))
        
        x_offset = 0
        x_tick_pos = []
        x_tick_labels = []
        
        for sport_idx, sport_key in enumerate(results_dict.keys()):
            for model_idx, model_name in enumerate(model_names):
                result = results_dict[sport_key][model_name]
                cv_mean = result['cv_mean'] * 100
                cv_std = result['cv_std'] * 100
                
                x_pos = sport_idx * 4 + model_idx
                
                ax.bar(x_pos, cv_mean, color=self.palette[model_idx],
                      edgecolor='white', linewidth=0.8, alpha=0.85)
                ax.errorbar(x_pos, cv_mean, yerr=cv_std,
                           fmt='none', color='#333', capsize=3, linewidth=1.2, alpha=0.7)
                
                # Add value label
                ax.text(x_pos, cv_mean + cv_std + 1.5, f'{cv_mean:.1f}%',
                       ha='center', va='bottom', fontsize=8, fontweight='bold')
            
            x_tick_pos.append(sport_idx * 4 + 1)
            x_tick_labels.append(f'{sports_emoji[sport_idx]} {sports_list[sport_idx]}')
        
        ax.set_xticks(x_tick_pos)
        ax.set_xticklabels(x_tick_labels, fontsize=11, fontweight='bold')
        ax.set_ylabel('CV Accuracy (%)', fontsize=12, fontweight='bold')
        ax.set_ylim(50, 100)
        ax.set_title('5-Fold Cross-Validation Accuracy — All Sports & Models',
                    fontsize=13, fontweight='bold')
        ax.axhline(80, color='grey', linestyle='--', linewidth=0.8, alpha=0.5, label='80% Threshold')
        ax.grid(axis='y', alpha=0.3)
        
        # Create legend
        legend_patches = [mpatches.Patch(color=self.palette[i], label=model_names[i])
                         for i in range(len(model_names))]
        ax.legend(handles=legend_patches, fontsize=10, loc='lower right')
        
        plt.tight_layout()
        self.save_figure('05_cv_comparison.png')
