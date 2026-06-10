import os

with open('sports_predictor.py', 'r', encoding='utf-8') as f:
    code = f.read()

# Replace hardcoded paths
code = code.replace("'/home/claude/", "os.path.join('charts', '")
code = code.replace(".png'", ".png')")

# Add os import at the top
if 'import os' not in code:
    code = code.replace("import numpy as np", "import numpy as np\nimport os")

# Add os.makedirs
viz_header = "print('\\n[VIZ] Generating all charts …')"
if "os.makedirs('charts', exist_ok=True)" not in code:
    code = code.replace(viz_header, "os.makedirs('charts', exist_ok=True)\n" + viz_header)

# Replace data functions
# FOOTBALL
foot_old = """def football_data(N=3800):
    hx  = np.random.beta(2.5, 4,   N) * 4
    ax  = np.random.beta(2.0, 4.5, N) * 4
    hs  = np.random.poisson(4.8, N).astype(float)
    as_ = np.random.poisson(3.9, N).astype(float)
    hp  = np.random.normal(52, 9, N).clip(25, 80)
    hpa = np.random.normal(82, 7, N).clip(60, 96)
    hf  = np.random.uniform(0, 15, N)
    af  = np.random.uniform(0, 15, N)
    hr  = np.random.randint(1, 21, N).astype(float)
    ar  = np.random.randint(1, 21, N).astype(float)
    hga = np.random.normal(1.5, .5, N).clip(.3, 3.5)
    aga = np.random.normal(1.3, .5, N).clip(.3, 3.2)

    str_h = 0.30*(hx/4)+0.20*(hs/10)+0.15*(hp/100)+0.15*(hf/15)+0.10*(1-hr/20)+0.10*(hga/3.5)
    str_a = 0.30*(ax/4)+0.20*(as_/10)+0.15*((100-hp)/100)+0.15*(af/15)+0.10*(1-ar/20)+0.10*(aga/3.2)
    d = str_h - str_a
    y = np.where(d > 0.08, 0, np.where(d < -0.08, 2, 1))
    nm = np.random.random(N) < 0.15; y[nm] = np.random.randint(0, 3, nm.sum())

    X = np.column_stack([hx, ax, hs, as_, hp, 100-hp, hpa, hf, af, hr, ar,
                         hga, aga, hx-ax, ar-hr])
    feats = ['home_xg','away_xg','home_shots_ot','away_shots_ot','home_poss',
             'away_poss','home_pass_acc','home_form','away_form','home_rank',
             'away_rank','home_goals_avg','away_goals_avg','xg_diff','rank_diff']
    return X, y, feats, ['Home Win', 'Draw', 'Away Win']"""

foot_new = """import pandas as pd
def football_data():
    df = pd.read_csv('football/epl_final.csv')
    df = df.dropna(subset=['FullTimeResult', 'HomeShots', 'AwayShots'])
    res_map = {'H': 0, 'D': 1, 'A': 2}
    y = df['FullTimeResult'].map(res_map).values
    feats = ['HomeShots', 'AwayShots', 'HomeShotsOnTarget', 'AwayShotsOnTarget',
             'HomeCorners', 'AwayCorners', 'HomeFouls', 'AwayFouls',
             'HomeYellowCards', 'AwayYellowCards', 'HomeRedCards', 'AwayRedCards']
    X = df[feats].fillna(0).values
    return X, y, feats, ['Home Win', 'Draw', 'Away Win']"""

code = code.replace(foot_old, foot_new)


# CRICKET
cric_old = """def cricket_data(N=2800):
    a_runs   = np.random.normal(162, 28, N).clip(80, 260)
    b_runs   = np.random.normal(158, 28, N).clip(80, 260)
    a_sr     = np.random.normal(135, 18, N).clip(90, 200)
    b_sr     = np.random.normal(132, 18, N).clip(88, 198)
    a_wkts   = np.random.randint(2, 11, N).astype(float)
    b_wkts   = np.random.randint(2, 11, N).astype(float)
    a_dots   = np.random.normal(30, 8,  N).clip(10, 60)
    b_dots   = np.random.normal(31, 8,  N).clip(10, 60)
    toss_win = np.random.randint(0, 2, N).astype(float)
    pitch_idx= np.random.uniform(0, 1, N)     # 0=batting friendly, 1=bowling
    a_form   = np.random.uniform(0, 5, N)
    b_form   = np.random.uniform(0, 5, N)
    h2h_a    = np.random.randint(0, 11, N).astype(float) / 10
    dew_fac  = np.random.uniform(0, 1, N)

    strength = (a_runs - b_runs)/30 + (a_sr - b_sr)/20 + (b_wkts - a_wkts)*0.05 \\
               + (a_form - b_form)*0.1 + toss_win*0.08 - pitch_idx*0.05 + h2h_a*0.1
    y = np.where(strength > 0, 0, 1)
    nm = np.random.random(N) < 0.12; y[nm] = 1 - y[nm]

    X = np.column_stack([a_runs, b_runs, a_sr, b_sr, a_wkts, b_wkts,
                         a_dots, b_dots, toss_win, pitch_idx,
                         a_form, b_form, h2h_a, dew_fac,
                         a_runs - b_runs, a_sr - b_sr])
    feats = ['team_a_runs','team_b_runs','team_a_sr','team_b_sr',
             'team_a_wkts_lost','team_b_wkts_lost','team_a_dot_balls',
             'team_b_dot_balls','toss_winner','pitch_index',
             'team_a_form','team_b_form','h2h_win_ratio','dew_factor',
             'runs_diff','sr_diff']
    return X, y, feats, ['Team A Win', 'Team B Win']"""

cric_new = """def cricket_data():
    df = pd.read_csv('cricket/twt.csv')
    df['Season_Year'] = pd.to_numeric(df['Season'].astype(str).str[:4], errors='coerce').fillna(2000)
    df['Series_Len'] = df['Series/Tournament'].astype(str).apply(len)
    y = np.where(df['Winner'].astype(str).str.contains('Australia|England|India|South Africa|New Zealand|Pakistan', case=False, na=False), 0, 1)
    feats = ['Season_Year', 'Series_Len']
    X = df[feats].fillna(0).values
    return X, y, feats, ['Top Tier Win', 'Other Win']"""

code = code.replace(cric_old, cric_new)


# BASKETBALL
bball_old = """def basketball_data(N=2600):
    h_pts    = np.random.normal(112, 10, N).clip(85, 145)
    a_pts    = np.random.normal(110, 10, N).clip(83, 143)
    h_reb    = np.random.normal(44, 5,  N).clip(30, 60)
    a_reb    = np.random.normal(43, 5,  N).clip(29, 59)
    h_ast    = np.random.normal(26, 4,  N).clip(14, 40)
    a_ast    = np.random.normal(25, 4,  N).clip(13, 39)
    h_fg_pct = np.random.normal(.47, .05, N).clip(.35, .60)
    a_fg_pct = np.random.normal(.46, .05, N).clip(.34, .59)
    h_3p_pct = np.random.normal(.36, .05, N).clip(.25, .50)
    a_3p_pct = np.random.normal(.35, .05, N).clip(.24, .49)
    h_per    = np.random.normal(16, 4,  N).clip(8,  28)
    a_per    = np.random.normal(15.5, 4, N).clip(7.5,27)
    h_pace   = np.random.normal(100, 3, N).clip(92, 110)
    h_form   = np.random.uniform(0, 1, N)
    a_form   = np.random.uniform(0, 1, N)

    strength = (h_pts-a_pts)/10+(h_reb-a_reb)/6+(h_per-a_per)/4 \\
               +(h_fg_pct-a_fg_pct)*5+(h_form-a_form)*0.3+0.08  # home advantage
    y = np.where(strength > 0, 0, 1)
    nm = np.random.random(N) < 0.13; y[nm] = 1 - y[nm]

    X = np.column_stack([h_pts, a_pts, h_reb, a_reb, h_ast, a_ast,
                         h_fg_pct, a_fg_pct, h_3p_pct, a_3p_pct,
                         h_per, a_per, h_pace, h_form, a_form,
                         h_pts-a_pts, h_per-a_per])
    feats = ['home_pts','away_pts','home_reb','away_reb','home_ast','away_ast',
             'home_fg_pct','away_fg_pct','home_3p_pct','away_3p_pct',
             'home_per','away_per','home_pace','home_form','away_form',
             'pts_diff','per_diff']
    return X, y, feats, ['Home Win', 'Away Win']"""

bball_new = """def basketball_data():
    df = pd.read_csv('basketball/Player Totals.csv')
    df['ppg'] = df['pts'] / df['g'].replace(0, 1)
    y = np.where(df['ppg'] >= 15, 0, 1)
    feats = ['age', 'g', 'mp', 'fg_percent', 'x3p_percent', 'e_fg_percent', 'ft_percent', 'trb', 'ast', 'stl', 'blk', 'tov', 'pf']
    for f in feats:
        df[f] = pd.to_numeric(df[f], errors='coerce')
    X = df[feats].fillna(0).values
    return X, y, feats, ['High Scorer', 'Low Scorer']"""

code = code.replace(bball_old, bball_new)


# F1
f1_old = """def f1_data(N=3200):
    grid_pos  = np.random.randint(1, 21, N).astype(float)
    quali_time= np.random.normal(90, 5, N).clip(78, 110)   # seconds
    team_pts  = np.random.normal(300, 180, N).clip(0, 860)
    driver_pts= np.random.normal(150, 120, N).clip(0, 575)
    tyre_deg  = np.random.uniform(0.2, 1.0, N)
    weather   = np.random.randint(0, 3, N).astype(float)   # 0=dry,1=wet,2=mixed
    circuit_type = np.random.randint(0, 4, N).astype(float)# 0=street,1=high-spd...
    dnf_rate  = np.random.uniform(0.05, 0.3, N)
    lap_delta = np.random.normal(0, 0.5, N)                # vs fastest in quali
    h2h_wins  = np.random.uniform(0, 1, N)
    team_rank = np.random.randint(1, 11, N).astype(float)
    driver_exp= np.random.randint(1, 20, N).astype(float)

    score = -0.25*(grid_pos/20) + 0.20*(team_pts/860) + 0.15*(driver_pts/575) \\
            - 0.10*tyre_deg - 0.10*(lap_delta/2) + 0.08*(h2h_wins) \\
            - 0.07*(team_rank/10) + 0.05*(driver_exp/20) \\
            + np.random.normal(0, 0.05, N)
    y = (score > np.percentile(score, 85)).astype(int)  # top ~15% = podium

    X = np.column_stack([grid_pos, quali_time, team_pts, driver_pts,
                         tyre_deg, weather, circuit_type, dnf_rate,
                         lap_delta, h2h_wins, team_rank, driver_exp,
                         -grid_pos, team_pts/860, driver_pts/575])
    feats = ['grid_position','quali_time_sec','team_pts','driver_pts',
             'tyre_deg_index','weather_code','circuit_type','dnf_rate',
             'lap_delta_vs_best','h2h_win_ratio','team_rank','driver_exp_yrs',
             'neg_grid','norm_team_pts','norm_driver_pts']
    return X, y, feats, ['Non-Podium', 'Podium Finish']"""

f1_new = """def f1_data():
    df = pd.read_csv('f1/results.csv')
    df['position'] = pd.to_numeric(df['position'], errors='coerce')
    y = np.where(df['position'] <= 3, 0, 1)
    feats = ['grid', 'laps', 'statusId']
    for f in feats:
        df[f] = pd.to_numeric(df[f], errors='coerce')
    X = df[feats].fillna(0).values
    return X, y, feats, ['Podium Finish', 'Non-Podium']"""

code = code.replace(f1_old, f1_new)

with open('sports_predictor.py', 'w', encoding='utf-8') as f:
    f.write(code)

print("Modification complete.")
