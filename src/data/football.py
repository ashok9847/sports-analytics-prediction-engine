import pandas as pd
import numpy as np
import os

def generate_football_data(*args, **kwargs):
    csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'football', 'epl_final.csv')
    df = pd.read_csv(csv_path)
    df = df.dropna(subset=['FullTimeResult', 'HomeShots', 'AwayShots'])
    res_map = {'H': 0, 'D': 1, 'A': 2}
    y = df['FullTimeResult'].map(res_map).values
    feats = ['HomeShots', 'AwayShots', 'HomeShotsOnTarget', 'AwayShotsOnTarget',
             'HomeCorners', 'AwayCorners', 'HomeFouls', 'AwayFouls',
             'HomeYellowCards', 'AwayYellowCards', 'HomeRedCards', 'AwayRedCards']
    X = df[feats].fillna(0).values
    return X, y, feats, ['Home Win', 'Draw', 'Away Win']
