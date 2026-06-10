import pandas as pd
import numpy as np
import os

def generate_cricket_data(N=None, *args, **kwargs):
    csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'cricket', 'twt.csv')
    df = pd.read_csv(csv_path)
    
    # Extract features STRICTLY from the user's provided dataset
    df['Season_Year'] = pd.to_numeric(df['Season'].astype(str).str[:4], errors='coerce').fillna(2000)
    df['Series_Len'] = df['Series/Tournament'].astype(str).apply(len)
    
    # Extract Margin metric if possible, otherwise length of margin string
    df['Margin_Metric'] = df['Margin'].astype(str).apply(len)
    
    y = np.where(df['Winner'].astype(str).str.contains('Australia|England|India|South Africa|New Zealand|Pakistan', case=False, na=False), 0, 1)
    
    feats = ['Season_Year', 'Series_Len', 'Margin_Metric']
    X = df[feats].fillna(0).values
    
    # If N is provided and less than dataset size, randomly sample
    if N is not None and N < len(X):
        idx = np.random.choice(len(X), N, replace=False)
        X = X[idx]
        y = y[idx]
        
    return X, y, feats, ['Top Tier Win', 'Other Win']
