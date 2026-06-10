import pandas as pd
import numpy as np
import os

def generate_f1_data(*args, **kwargs):
    csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'f1', 'results.csv')
    df = pd.read_csv(csv_path)
    df['position'] = pd.to_numeric(df['position'], errors='coerce')
    y = np.where(df['position'] <= 3, 0, 1)
    feats = ['grid', 'laps', 'statusId']
    for f in feats:
        df[f] = pd.to_numeric(df[f], errors='coerce')
    X = df[feats].fillna(0).values
    return X, y, feats, ['Podium Finish', 'Non-Podium']
