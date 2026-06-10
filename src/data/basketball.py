import pandas as pd
import numpy as np
import os

def generate_basketball_data(*args, **kwargs):
    csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'basketball', 'Player Totals.csv')
    df = pd.read_csv(csv_path)
    df['ppg'] = df['pts'] / df['g'].replace(0, 1)
    y = np.where(df['ppg'] >= 15, 0, 1)
    feats = ['age', 'g', 'mp', 'fg_percent', 'x3p_percent', 'e_fg_percent', 'ft_percent', 'trb', 'ast', 'stl', 'blk', 'tov', 'pf']
    for f in feats:
        df[f] = pd.to_numeric(df[f], errors='coerce')
    X = df[feats].fillna(0).values
    return X, y, feats, ['High Scorer', 'Low Scorer']
