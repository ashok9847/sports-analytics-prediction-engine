import pandas as pd
import numpy as np

# FOOTBALL
print("=== FOOTBALL ===")
df_foot = pd.read_csv("football/epl_final.csv")
df_foot = df_foot.dropna(subset=['FullTimeResult', 'HomeShots', 'AwayShots'])
res_map = {'H': 0, 'D': 1, 'A': 2}
y_foot = df_foot['FullTimeResult'].map(res_map).values
feats_foot = ['HomeShots', 'AwayShots', 'HomeShotsOnTarget', 'AwayShotsOnTarget',
              'HomeCorners', 'AwayCorners', 'HomeFouls', 'AwayFouls',
              'HomeYellowCards', 'AwayYellowCards', 'HomeRedCards', 'AwayRedCards']
X_foot = df_foot[feats_foot].fillna(0).values
print(f"Football X: {X_foot.shape}, y: {y_foot.shape}")

# CRICKET
print("=== CRICKET ===")
df_cric = pd.read_csv("cricket/twt.csv")
print("Cricket columns:", df_cric.columns)
# It seems cricket doesn't have match stats. Let's see if we can predict winner based on some dummy feature or text processing?
# Or maybe we skip real data for cricket and keep synthetic, or predict if margin is > 5 wkts/runs?
# But we need features! Maybe we can just extract teams and use one-hot encoding for team A and team B?

# BASKETBALL
print("=== BASKETBALL ===")
df_bball = pd.read_csv("basketball/Player Totals.csv")
print("Bball columns:", df_bball.columns)
# Let's predict if player is a starter (gs > 40) or high scorer (pts > 1000)?
# original bball task: Home vs Away win. Let's adapt it to predict if player averages > 15 PPG?
df_bball['ppg'] = df_bball['pts'] / df_bball['g'].replace(0, 1)
y_bball = np.where(df_bball['ppg'] >= 15, 0, 1)
feats_bball = ['age', 'g', 'mp', 'fg_percent', 'x3p_percent', 'e_fg_percent', 'ft_percent', 'trb', 'ast', 'stl', 'blk', 'tov', 'pf']
# need to convert to numeric and handle NA
for f in feats_bball:
    df_bball[f] = pd.to_numeric(df_bball[f], errors='coerce')
X_bball = df_bball[feats_bball].fillna(0).values
print(f"Bball X: {X_bball.shape}, y: {y_bball.shape}")

# F1
print("=== F1 ===")
df_f1 = pd.read_csv("f1/results.csv")
print("F1 columns:", df_f1.columns)
df_f1['position'] = pd.to_numeric(df_f1['position'], errors='coerce')
y_f1 = np.where(df_f1['position'] <= 3, 0, 1) # 0 = podium, 1 = non-podium
feats_f1 = ['grid', 'laps', 'statusId']
# original had grid_position, quali_time, team_pts, etc.
# let's just use what's available
for f in feats_f1:
    df_f1[f] = pd.to_numeric(df_f1[f], errors='coerce')
X_f1 = df_f1[feats_f1].fillna(0).values
print(f"F1 X: {X_f1.shape}, y: {y_f1.shape}")

