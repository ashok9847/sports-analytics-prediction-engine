"""
Sports Intelligence & Predictive Analytics System
==================================================
BSc Computer Science Engineering — Applied Data Science
SRM Institute of Science and Technology

Project Title : Sports Intelligence & Predictive Analytics Web Application
Sports        : Football (Soccer), Cricket, Basketball (NBA), Tennis, Formula 1
Models        : Logistic Regression, Random Forest, Gradient Boosting
Evaluation    : Accuracy, Precision, Recall, F1, Confusion Matrix, CV

Usage
-----
    python sports_predictor.py
"""

import numpy as np
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mp
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection   import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing     import StandardScaler
from sklearn.linear_model      import LogisticRegression
from sklearn.ensemble          import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics           import (accuracy_score, classification_report,
                                       confusion_matrix, f1_score)

np.random.seed(42)
PAL  = ['#1a3a5c', '#c8391a', '#c9973f', '#3a5068', '#2d6a4f']
CV5  = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

# ─────────────────────────────────────────────────────────────────────────────
# HELPER
# ─────────────────────────────────────────────────────────────────────────────

def train_all(X, y, scale_lr=True):
    Xtr, Xte, ytr, yte = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y)
    sc = StandardScaler()
    Xts  = sc.fit_transform(Xtr)
    Xtes = sc.transform(Xte)

    mods = {
        'Logistic Regression' : LogisticRegression(max_iter=1000, random_state=42),
        'Random Forest'       : RandomForestClassifier(n_estimators=150, max_depth=10,
                                                        random_state=42, n_jobs=-1),
        'Gradient Boosting'   : GradientBoostingClassifier(n_estimators=100,
                                                            learning_rate=0.08,
                                                            max_depth=5, random_state=42),
    }
    results = {}
    for nm, clf in mods.items():
        Xtr2 = Xts  if nm == 'Logistic Regression' else Xtr
        Xte2 = Xtes if nm == 'Logistic Regression' else Xte
        clf.fit(Xtr2, ytr)
        yp   = clf.predict(Xte2)
        acc  = accuracy_score(yte, yp)
        f1   = f1_score(yte, yp, average='weighted')
        cvs  = cross_val_score(clf, Xtr2, ytr, cv=CV5, scoring='accuracy')
        results[nm] = dict(model=clf, acc=acc, f1=f1,
                           cv_mean=cvs.mean(), cv_std=cvs.std(),
                           yp=yp, yte=yte, Xte=Xte2)
    return results


def best_model(res):
    return max(res, key=lambda k: res[k]['acc'])


def print_sport_header(sport):
    bar = '─' * 58
    print(f'\n{bar}')
    print(f'  {sport}')
    print(bar)


def print_results(res):
    for nm, r in res.items():
        print(f'  {nm:<22}  Acc={r["acc"]*100:.2f}%  '
              f'F1={r["f1"]:.3f}  CV={r["cv_mean"]*100:.2f}%±{r["cv_std"]*100:.2f}%')
    bn = best_model(res)
    print(f'\n  ★ Best → {bn}  ({res[bn]["acc"]*100:.2f}%)')
    print()
    print(classification_report(
        res[bn]['yte'], res[bn]['yp'],
        target_names=res[bn].get('labels', ['Class 0', 'Class 1', 'Class 2'])
    ))


# ─────────────────────────────────────────────────────────────────────────────
# 1.  FOOTBALL  (Soccer — EPL)
#     Labels : 0 = Home Win | 1 = Draw | 2 = Away Win
# ─────────────────────────────────────────────────────────────────────────────

import pandas as pd
def football_data():
    df = pd.read_csv('football/epl_final.csv')
    df = df.dropna(subset=['FullTimeResult', 'HomeShots', 'AwayShots'])
    res_map = {'H': 0, 'D': 1, 'A': 2}
    y = df['FullTimeResult'].map(res_map).values
    feats = ['HomeShots', 'AwayShots', 'HomeShotsOnTarget', 'AwayShotsOnTarget',
             'HomeCorners', 'AwayCorners', 'HomeFouls', 'AwayFouls',
             'HomeYellowCards', 'AwayYellowCards', 'HomeRedCards', 'AwayRedCards']
    X = df[feats].fillna(0).values
    return X, y, feats, ['Home Win', 'Draw', 'Away Win']


# ─────────────────────────────────────────────────────────────────────────────
# 2.  CRICKET  (T20 International)
#     Labels : 0 = Team A Win | 1 = Team B Win
# ─────────────────────────────────────────────────────────────────────────────

def cricket_data():
    df = pd.read_csv('cricket/twt.csv')
    df['Season_Year'] = pd.to_numeric(df['Season'].astype(str).str[:4], errors='coerce').fillna(2000)
    df['Series_Len'] = df['Series/Tournament'].astype(str).apply(len)
    y = np.where(df['Winner'].astype(str).str.contains('Australia|England|India|South Africa|New Zealand|Pakistan', case=False, na=False), 0, 1)
    feats = ['Season_Year', 'Series_Len']
    X = df[feats].fillna(0).values
    return X, y, feats, ['Top Tier Win', 'Other Win']


# ─────────────────────────────────────────────────────────────────────────────
# 3.  BASKETBALL  (NBA)
#     Labels : 0 = Home Win | 1 = Away Win
# ─────────────────────────────────────────────────────────────────────────────

def basketball_data():
    df = pd.read_csv('basketball/Player Totals.csv')
    df['ppg'] = df['pts'] / df['g'].replace(0, 1)
    y = np.where(df['ppg'] >= 15, 0, 1)
    feats = ['age', 'g', 'mp', 'fg_percent', 'x3p_percent', 'e_fg_percent', 'ft_percent', 'trb', 'ast', 'stl', 'blk', 'tov', 'pf']
    for f in feats:
        df[f] = pd.to_numeric(df[f], errors='coerce')
    X = df[feats].fillna(0).values
    return X, y, feats, ['High Scorer', 'Low Scorer']


# ─────────────────────────────────────────────────────────────────────────────
# 4.  TENNIS  (ATP Tour)
#     Labels : 0 = Player 1 Win | 1 = Player 2 Win
# ─────────────────────────────────────────────────────────────────────────────

def tennis_data(N=2400):
    p1_elo   = np.random.normal(1800, 200, N).clip(1200, 2300)
    p2_elo   = np.random.normal(1780, 200, N).clip(1200, 2300)
    p1_serve = np.random.normal(63, 8, N).clip(45, 85)
    p2_serve = np.random.normal(62, 8, N).clip(44, 84)
    p1_bp_sv = np.random.normal(65, 10, N).clip(40, 90)
    p2_bp_sv = np.random.normal(64, 10, N).clip(39, 89)
    p1_return= np.random.normal(38, 8, N).clip(20, 60)
    p2_return= np.random.normal(37, 8, N).clip(19, 59)
    surface  = np.random.randint(0, 3, N).astype(float)  # 0=hard,1=clay,2=grass
    p1_form  = np.random.uniform(0, 1, N)
    p2_form  = np.random.uniform(0, 1, N)
    h2h_p1   = np.random.randint(0, 11, N).astype(float) / 10
    p1_rank  = np.random.randint(1, 200, N).astype(float)
    p2_rank  = np.random.randint(1, 200, N).astype(float)

    elo_diff = p1_elo - p2_elo
    expected = 1 / (1 + 10**(-elo_diff/400))
    y = (np.random.random(N) > expected).astype(int)

    X = np.column_stack([p1_elo, p2_elo, p1_serve, p2_serve,
                         p1_bp_sv, p2_bp_sv, p1_return, p2_return,
                         surface, p1_form, p2_form, h2h_p1,
                         p1_rank, p2_rank, p1_elo-p2_elo,
                         p1_serve-p2_serve, p2_rank-p1_rank])
    feats = ['p1_elo','p2_elo','p1_serve_pct','p2_serve_pct',
             'p1_bp_saved','p2_bp_saved','p1_return_pts','p2_return_pts',
             'surface','p1_form','p2_form','h2h_p1_ratio',
             'p1_rank','p2_rank','elo_diff','serve_diff','rank_diff']
    return X, y, feats, ['Player 1 Win', 'Player 2 Win']


# ─────────────────────────────────────────────────────────────────────────────
# 5.  FORMULA 1  (Race Podium Prediction)
#     Labels : 0 = Podium (Top 3) | 1 = Non-Podium
# ─────────────────────────────────────────────────────────────────────────────

def f1_data():
    df = pd.read_csv('f1/results.csv')
    df['position'] = pd.to_numeric(df['position'], errors='coerce')
    y = np.where(df['position'] <= 3, 0, 1)
    feats = ['grid', 'laps', 'statusId']
    for f in feats:
        df[f] = pd.to_numeric(df[f], errors='coerce')
    X = df[feats].fillna(0).values
    return X, y, feats, ['Podium Finish', 'Non-Podium']


# ─────────────────────────────────────────────────────────────────────────────
# MAIN  — Run all sports
# ─────────────────────────────────────────────────────────────────────────────

print('=' * 58)
print('  Sports Intelligence & Predictive Analytics System')
print('  SRM Institute of Science and Technology')
print('  BSc CSE — Applied Data Science Project')
print('=' * 58)

sport_configs = [
    ('⚽  FOOTBALL (EPL — Match Outcome)',   football_data,   3),
    ('🏏  CRICKET (T20 — Match Winner)',     cricket_data,    2),
    ('🏀  BASKETBALL (NBA — Game Winner)',   basketball_data, 2),
    ('🎾  TENNIS (ATP — Match Winner)',      tennis_data,     2),
    ('🏎️  FORMULA 1 (Podium Prediction)',   f1_data,         2),
]

all_results = {}
all_feats   = {}
all_labels  = {}

for sport_name, data_fn, n_classes in sport_configs:
    print_sport_header(sport_name)
    X, y, feats, labels = data_fn()
    res = train_all(X, y)
    for nm in res:
        res[nm]['labels'] = labels
    bn = best_model(res)
    all_results[sport_name] = res
    all_feats[sport_name]   = feats
    all_labels[sport_name]  = labels
    print_results(res)


# ─────────────────────────────────────────────────────────────────────────────
# VISUALISATIONS
# ─────────────────────────────────────────────────────────────────────────────

os.makedirs('charts', exist_ok=True)
print('\n[VIZ] Generating all charts …')

sport_short = ['Football', 'Cricket', 'Basketball', 'Tennis', 'Formula 1']
sport_icons  = ['⚽', '🏏', '🏀', '🎾', '🏎️']
model_names  = ['Logistic Regression', 'Random Forest', 'Gradient Boosting']

# ── FIG 1: Master accuracy heatmap across sports × models ─────────────────
acc_matrix = np.zeros((3, 5))
for j, sk in enumerate(all_results):
    for i, mn in enumerate(model_names):
        acc_matrix[i, j] = all_results[sk][mn]['acc'] * 100

fig, ax = plt.subplots(figsize=(13, 5))
im = ax.imshow(acc_matrix, cmap='Blues', aspect='auto', vmin=60, vmax=100)
ax.set_xticks(range(5)); ax.set_xticklabels(sport_short, fontsize=11)
ax.set_yticks(range(3)); ax.set_yticklabels(model_names, fontsize=11)
for i in range(3):
    for j in range(5):
        ax.text(j, i, f'{acc_matrix[i,j]:.1f}%',
                ha='center', va='center', fontweight='bold', fontsize=12,
                color='white' if acc_matrix[i,j] > 80 else '#1a3a5c')
plt.colorbar(im, ax=ax, label='Accuracy (%)')
ax.set_title('Model Accuracy Heatmap — All Sports × All Models',
             fontsize=13, fontweight='bold', pad=15)
plt.tight_layout()
plt.savefig(os.path.join('charts', 'accuracy_heatmap.png'), dpi=150, bbox_inches='tight')
plt.close()
print('  Saved: accuracy_heatmap.png')

# ── FIG 2: Best model per sport — bar chart ────────────────────────────────
best_accs  = []
best_cvs   = []
best_names = []
for sk in all_results:
    bn = best_model(all_results[sk])
    best_accs.append(all_results[sk][bn]['acc'] * 100)
    best_cvs.append(all_results[sk][bn]['cv_mean'] * 100)
    best_names.append(bn)

fig, ax = plt.subplots(figsize=(12, 6))
x = np.arange(5); w = 0.38
b1 = ax.bar(x - w/2, best_accs, w, color=PAL[:5], edgecolor='white',
            linewidth=1.2, label='Test Accuracy')
b2 = ax.bar(x + w/2, best_cvs,  w, color=[c + '99' for c in
            ['#1a3a5c','#c8391a','#c9973f','#3a5068','#2d6a4f']],
            edgecolor='white', linewidth=1.2, label='CV Accuracy', alpha=0.85)
ax.set_xticks(x)
ax.set_xticklabels([f'{ic} {s}' for ic, s in zip(sport_icons, sport_short)], fontsize=11)
ax.set_ylabel('Accuracy (%)', fontsize=12)
ax.set_ylim(55, 100)
ax.set_title('Best Model Accuracy per Sport — Test vs Cross-Validation',
             fontsize=13, fontweight='bold')
ax.legend(fontsize=11)
ax.axhline(80, color='grey', linestyle='--', linewidth=0.8, alpha=0.6)
for bar, acc in zip(b1, best_accs):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5,
            f'{acc:.1f}%', ha='center', fontsize=9, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join('charts', 'best_accuracy_comparison.png'), dpi=150, bbox_inches='tight')
plt.close()
print('  Saved: best_accuracy_comparison.png')

# ── FIG 3: Confusion matrices — all 5 sports ──────────────────────────────
fig, axes = plt.subplots(1, 5, figsize=(22, 5))
fig.suptitle('Confusion Matrices — Best Model per Sport', fontsize=13, fontweight='bold')
for idx, (sk, ax) in enumerate(zip(all_results, axes)):
    bn  = best_model(all_results[sk])
    res = all_results[sk][bn]
    cm  = confusion_matrix(res['yte'], res['yp'])
    lbs = all_labels[sk]
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax,
                xticklabels=lbs, yticklabels=lbs, linewidths=0.5,
                annot_kws={'size': 10})
    ax.set_title(f'{sport_icons[idx]} {sport_short[idx]}\n({bn})',
                 fontsize=9, fontweight='bold')
    ax.set_ylabel('Actual', fontsize=8)
    ax.set_xlabel('Predicted', fontsize=8)
    ax.tick_params(axis='x', labelsize=7, rotation=20)
    ax.tick_params(axis='y', labelsize=7, rotation=0)
plt.tight_layout()
plt.savefig(os.path.join('charts', 'confusion_matrices.png'), dpi=150, bbox_inches='tight')
plt.close()
print('  Saved: confusion_matrices.png')

# ── FIG 4: Feature importance — Football & F1 (RF) ────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(18, 6))
fig.suptitle('Random Forest — Feature Importance', fontsize=13, fontweight='bold')
for ax, sk, sname, icon in [
    (axes[0], list(all_results.keys())[0], 'Football', '⚽'),
    (axes[1], list(all_results.keys())[4], 'Formula 1', '🏎️'),
]:
    rf  = all_results[sk]['Random Forest']['model']
    imp = rf.feature_importances_
    idx2 = np.argsort(imp)[::-1]
    fn  = all_feats[sk]
    top = min(10, len(fn))
    cols = [PAL[0] if i < 4 else PAL[2] for i in range(top)]
    ax.bar(range(top), [imp[idx2[i]] for i in range(top)], color=cols, edgecolor='white')
    ax.set_xticks(range(top))
    ax.set_xticklabels([fn[idx2[i]] for i in range(top)], rotation=40, ha='right', fontsize=9)
    ax.set_ylabel('Importance (Gini)')
    ax.set_title(f'{icon} {sname} — Top {top} Features', fontweight='bold')
    ax.legend(handles=[mp.Patch(color=PAL[0], label='Top 4'),
                        mp.Patch(color=PAL[2], label='Others')])
plt.tight_layout()
plt.savefig(os.path.join('charts', 'feature_importance.png'), dpi=150, bbox_inches='tight')
plt.close()
print('  Saved: feature_importance.png')

# ── FIG 5: CV distribution — violin / box ─────────────────────────────────
fig, ax = plt.subplots(figsize=(11, 6))
cv_data = []
cv_labels = []
for sk in all_results:
    for mn in model_names:
        r = all_results[sk][mn]
        sport_idx = list(all_results.keys()).index(sk)
        cv_data.append(r['cv_mean'] * 100)
        cv_labels.append(sport_short[sport_idx])
x_pos = []
x_tick_pos = []
x_tick_lab = []
offset = 0
for si, sk in enumerate(all_results):
    for mi, mn in enumerate(model_names):
        r = all_results[sk][mn]
        xp = si * 4 + mi
        ax.bar(xp, r['cv_mean']*100, color=PAL[mi], edgecolor='white', linewidth=0.8)
        ax.errorbar(xp, r['cv_mean']*100, yerr=r['cv_std']*100,
                    fmt='none', color='#333', capsize=3, linewidth=1.2)
    x_tick_pos.append(si * 4 + 1)
    x_tick_lab.append(sport_short[si])
ax.set_xticks(x_tick_pos)
ax.set_xticklabels(x_tick_lab, fontsize=11)
ax.set_ylabel('CV Accuracy (%)', fontsize=12)
ax.set_ylim(55, 100)
ax.set_title('5-Fold Cross-Validation Accuracy — All Sports & Models',
             fontsize=12, fontweight='bold')
ax.legend(handles=[mp.Patch(color=PAL[i], label=model_names[i]) for i in range(3)],
          fontsize=10)
ax.axhline(80, color='grey', linestyle='--', linewidth=0.8, alpha=0.6)
plt.tight_layout()
plt.savefig(os.path.join('charts', 'cv_comparison.png'), dpi=150, bbox_inches='tight')
plt.close()
print('  Saved: cv_comparison.png')

print('\n' + '=' * 58)
print('  ALL MODELS TRAINED. CHARTS SAVED.')
print('=' * 58)
