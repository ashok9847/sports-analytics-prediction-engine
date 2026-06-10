import os

def rewrite_file(filepath, content):
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

# Football
foot_code = """import pandas as pd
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
"""
rewrite_file(r'src/data/football.py', foot_code)


# Cricket
cric_code = """import pandas as pd
import numpy as np
import os

def generate_cricket_data(*args, **kwargs):
    csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'cricket', 'twt.csv')
    df = pd.read_csv(csv_path)
    df['Season_Year'] = pd.to_numeric(df['Season'].astype(str).str[:4], errors='coerce').fillna(2000)
    df['Series_Len'] = df['Series/Tournament'].astype(str).apply(len)
    y = np.where(df['Winner'].astype(str).str.contains('Australia|England|India|South Africa|New Zealand|Pakistan', case=False, na=False), 0, 1)
    feats = ['Season_Year', 'Series_Len']
    X = df[feats].fillna(0).values
    return X, y, feats, ['Top Tier Win', 'Other Win']
"""
rewrite_file(r'src/data/cricket.py', cric_code)


# Basketball
bball_code = """import pandas as pd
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
"""
rewrite_file(r'src/data/basketball.py', bball_code)


# F1
f1_code = """import pandas as pd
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
"""
rewrite_file(r'src/data/formula1.py', f1_code)
print("Updated modular source files.")
