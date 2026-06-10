from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np
import os
import random

app = Flask(__name__, static_folder='static', static_url_path='/static', template_folder='templates')
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

# Load Datasets globally
DATA_DIR = os.path.dirname(os.path.abspath(__file__))

# Football
try:
    df_foot = pd.read_csv(os.path.join(DATA_DIR, 'football', 'epl_final.csv'))
    # Extract unique seasons for UI
    foot_seasons = sorted(df_foot['Season'].dropna().unique().tolist(), reverse=True)
    teams_foot = sorted(list(set(df_foot['HomeTeam'].dropna().unique()) | set(df_foot['AwayTeam'].dropna().unique())))
    
    team_strength = {}
    for team in teams_foot:
        hwins = len(df_foot[(df_foot['HomeTeam'] == team) & (df_foot['FullTimeResult'] == 'H')])
        awins = len(df_foot[(df_foot['AwayTeam'] == team) & (df_foot['FullTimeResult'] == 'A')])
        matches = len(df_foot[(df_foot['HomeTeam'] == team) | (df_foot['AwayTeam'] == team)])
        team_strength[team] = ((hwins + awins) / max(1, matches)) * 100
except Exception as e:
    df_foot = pd.DataFrame()
    foot_seasons = []
    teams_foot = ["Arsenal", "Chelsea", "Liverpool", "Man City", "Man United", "Tottenham"]
    team_strength = {t: 50 for t in teams_foot}

# Basketball
NBA_TEAMS = {
    "ATL": "Atlanta Hawks", "BOS": "Boston Celtics", "BKN": "Brooklyn Nets", "CHA": "Charlotte Hornets",
    "CHI": "Chicago Bulls", "CLE": "Cleveland Cavaliers", "DAL": "Dallas Mavericks", "DEN": "Denver Nuggets",
    "DET": "Detroit Pistons", "GSW": "Golden State Warriors", "HOU": "Houston Rockets", "IND": "Indiana Pacers",
    "LAC": "LA Clippers", "LAL": "Los Angeles Lakers", "MEM": "Memphis Grizzlies", "MIA": "Miami Heat",
    "MIL": "Milwaukee Bucks", "MIN": "Minnesota Timberwolves", "NOP": "New Orleans Pelicans", "NYK": "New York Knicks",
    "OKC": "Oklahoma City Thunder", "ORL": "Orlando Magic", "PHI": "Philadelphia 76ers", "PHO": "Phoenix Suns",
    "POR": "Portland Trail Blazers", "SAC": "Sacramento Kings", "SAS": "San Antonio Spurs", "TOR": "Toronto Raptors",
    "UTA": "Utah Jazz", "WAS": "Washington Wizards", "TOT": "Multiple Teams (Traded)",
    "NJN": "New Jersey Nets (Legacy)", "CHO": "Charlotte Hornets", "NOH": "New Orleans Hornets", "BRK": "Brooklyn Nets"
}

try:
    df_bball = pd.read_csv(os.path.join(DATA_DIR, 'basketball', 'Player Totals.csv'))
    bball_seasons = sorted(df_bball['season'].dropna().unique().tolist(), reverse=True)
    raw_bball_teams = sorted(list(df_bball['team'].dropna().unique()))
    
    bball_strength = {}
    for team in raw_bball_teams:
        if team not in NBA_TEAMS:
            continue
        full_name = NBA_TEAMS[team]
        team_df = df_bball[df_bball['team'] == team]
        total_pts = pd.to_numeric(team_df['pts'], errors='coerce').sum()
        total_ast = pd.to_numeric(team_df['ast'], errors='coerce').sum()
        total_trb = pd.to_numeric(team_df['trb'], errors='coerce').sum()
        bball_strength[full_name] = total_pts + total_ast + total_trb
        
    teams_bball = sorted(list(bball_strength.keys()))
    vals = list(bball_strength.values())
    mean_val = np.mean(vals) if vals else 1
    std_val = np.std(vals) if vals else 1
    for k in bball_strength:
        z = (bball_strength[k] - mean_val) / (std_val if std_val > 0 else 1)
        bball_strength[k] = max(10, min(90, 50 + (z * 15)))
except:
    df_bball = pd.DataFrame()
    bball_seasons = []
    teams_bball = list(NBA_TEAMS.values())[:10]
    bball_strength = {t: 50 for t in teams_bball}

# F1
try:
    df_f1 = pd.read_csv(os.path.join(DATA_DIR, 'f1', 'results.csv'))
    f1_seasons = ["2023", "2022", "2021", "2020", "2019"] # Mapped manually without races.csv
except:
    df_f1 = pd.DataFrame()
    f1_seasons = []

# Cricket
try:
    df_cric = pd.read_csv(os.path.join(DATA_DIR, 'cricket', 'twt.csv'))
    cric_seasons = sorted(df_cric['Season'].dropna().unique().tolist(), reverse=True)
    cric_wins = df_cric['Winner'].value_counts()
    cric_strength = {str(k): int(v) for k, v in cric_wins.items()}
    cric_max = max(cric_strength.values()) if cric_strength else 1
    for k in cric_strength:
        cric_strength[k] = (cric_strength[k] / cric_max) * 100
except:
    df_cric = pd.DataFrame()
    cric_seasons = []
    cric_strength = {}

# Baseball (MLB 1871-2025 — Pythagorean Expectation, all seasons)
import glob as _glob

MLB_TEAMS = {
    "ANA": "LA Angels", "ARI": "Arizona Diamondbacks", "ATL": "Atlanta Braves",
    "BAL": "Baltimore Orioles", "BOS": "Boston Red Sox", "CHA": "Chicago White Sox",
    "CHN": "Chicago Cubs", "CIN": "Cincinnati Reds", "CLE": "Cleveland Guardians",
    "COL": "Colorado Rockies", "DET": "Detroit Tigers", "HOU": "Houston Astros",
    "KCA": "Kansas City Royals", "LAN": "LA Dodgers", "MIA": "Miami Marlins",
    "MIL": "Milwaukee Brewers", "MIN": "Minnesota Twins", "NYA": "New York Yankees",
    "NYN": "New York Mets", "OAK": "Oakland Athletics", "PHI": "Philadelphia Phillies",
    "PIT": "Pittsburgh Pirates", "SDN": "San Diego Padres", "SEA": "Seattle Mariners",
    "SFN": "San Francisco Giants", "SLN": "St. Louis Cardinals", "TBA": "Tampa Bay Rays",
    "TEX": "Texas Rangers", "TOR": "Toronto Blue Jays", "WAS": "Washington Nationals",
    "BSN": "Boston Braves", "BRO": "Brooklyn Dodgers", "SLA": "St. Louis Browns",
    "PHA": "Philadelphia Athletics", "WSH": "Washington Senators", "CAL": "California Angels",
    "MON": "Montreal Expos", "FLO": "Florida Marlins", "TBD": "Tampa Bay Devil Rays",
    "ML4": "Milwaukee Brewers (AL)", "SEP": "Seattle Pilots", "LAA": "LA Angels (Pre-2005)",
}

def _compute_season_stats(df):
    stats = {}
    for _, row in df.iterrows():
        hteam = str(row.get('HomeTeam', '')).strip()
        vteam = str(row.get('VisitingTeam', '')).strip()
        try:
            hrs = float(row['HomeRunsScore'])
            vrs = float(row['VisitorRunsScored'])
        except (ValueError, TypeError):
            continue
        if not hteam or not vteam:
            continue
        for code in [hteam, vteam]:
            if code not in stats:
                stats[code] = {'RS': 0, 'RA': 0, 'W': 0, 'L': 0, 'G': 0}
        stats[hteam]['RS'] += hrs; stats[hteam]['RA'] += vrs; stats[hteam]['G'] += 1
        stats[vteam]['RS'] += vrs; stats[vteam]['RA'] += hrs; stats[vteam]['G'] += 1
        if hrs > vrs:
            stats[hteam]['W'] += 1; stats[vteam]['L'] += 1
        elif vrs > hrs:
            stats[vteam]['W'] += 1; stats[hteam]['L'] += 1
    for code in stats:
        rs, ra = stats[code]['RS'], stats[code]['RA']
        stats[code]['pyth'] = round((rs**2 / (rs**2 + ra**2 + 1e-9)) * 100, 2)
        stats[code]['full_name'] = MLB_TEAMS.get(code, code)
    return stats

try:
    baseball_dir = os.path.join(DATA_DIR, 'bsaeball')
    all_files = sorted(_glob.glob(os.path.join(baseball_dir, 'gl[0-9][0-9][0-9][0-9].txt')))
    baseball_season_data = {}
    recent_frames = []

    for fpath in all_files:
        year_str = os.path.basename(fpath)[2:6]
        year = int(year_str)
        try:
            df_yr = pd.read_csv(fpath, low_memory=False)
            baseball_season_data[year] = _compute_season_stats(df_yr)
            # Collect 4-col mini-frame from EVERY year for full H2H coverage
            mini = df_yr[['HomeTeam','VisitingTeam','HomeRunsScore','VisitorRunsScored']].copy()
            mini['_year'] = year
            recent_frames.append(mini)
        except Exception as ex:
            print(f"Skip {fpath}: {ex}")

    df_baseball = pd.concat(recent_frames, ignore_index=True) if recent_frames else pd.DataFrame()
    if not df_baseball.empty:
        df_baseball['HomeRunsScore']     = pd.to_numeric(df_baseball['HomeRunsScore'],     errors='coerce')
        df_baseball['VisitorRunsScored'] = pd.to_numeric(df_baseball['VisitorRunsScored'], errors='coerce')
        df_baseball.dropna(subset=['HomeRunsScore','VisitorRunsScored'], inplace=True)
    baseball_seasons_all = sorted(baseball_season_data.keys(), reverse=True)
    baseball_seasons = [str(y) for y in baseball_seasons_all]

    latest_year = baseball_seasons_all[0] if baseball_seasons_all else 2024
    latest_stats = baseball_season_data.get(latest_year, {})
    baseball_strength = {v['full_name']: v['pyth'] for v in latest_stats.values()}
    baseball_wins     = {v['full_name']: v['W']    for v in latest_stats.values()}
    baseball_games    = {v['full_name']: v['G']    for v in latest_stats.values()}
    teams_baseball    = sorted(set(
        MLB_TEAMS.get(c, c)
        for yr in list(baseball_seasons_all)[:5]
        for c in baseball_season_data.get(yr, {}).keys()
    ))

    # 2026 Prediction: weighted 3-year Pythagorean average
    pred_years = [y for y in [latest_year, latest_year-1, latest_year-2] if y in baseball_season_data]
    wts = [0.5, 0.3, 0.2][:len(pred_years)]
    pred_acc = {}
    for i, yr in enumerate(pred_years):
        for code, s in baseball_season_data[yr].items():
            nm = s['full_name']
            pred_acc.setdefault(nm, {'ps': 0, 'ws': 0})
            pred_acc[nm]['ps'] += s['pyth'] * wts[i]
            pred_acc[nm]['ws'] += wts[i]
    baseball_pred_2026 = {nm: round(v['ps']/v['ws'], 2) for nm, v in pred_acc.items() if v['ws'] > 0}

    print(f"Baseball OK: {len(all_files)} seasons ({baseball_seasons[-1]}-{baseball_seasons[0]})")

except Exception as e:
    print(f"Baseball data load error: {e}")
    df_baseball = pd.DataFrame()
    teams_baseball = list(MLB_TEAMS.values())
    baseball_strength = {t: 50.0 for t in teams_baseball}
    baseball_wins  = {t: 81 for t in teams_baseball}
    baseball_games = {t: 162 for t in teams_baseball}
    baseball_seasons = ["2025","2024","2023","2022","2021","2020","2019","2018"]
    baseball_season_data = {}
    baseball_pred_2026 = {}


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/seasons', methods=['GET'])
def get_seasons():
    sport = request.args.get('sport', 'football')
    if sport == 'football':
        return jsonify({"seasons": foot_seasons})
    elif sport == 'basketball':
        return jsonify({"seasons": bball_seasons})
    elif sport == 'cricket':
        return jsonify({"seasons": cric_seasons})
    elif sport == 'f1':
        return jsonify({"seasons": f1_seasons})
    elif sport == 'baseball':
        return jsonify({"seasons": ["2026 (Predict)"] + baseball_seasons})
    return jsonify({"seasons": []})

@app.route('/api/teams', methods=['GET'])
def get_teams():
    sport = request.args.get('sport', 'football')
    if sport == 'football':
        return jsonify({"teams": teams_foot})
    elif sport == 'basketball':
        return jsonify({"teams": teams_bball})
    elif sport == 'cricket':
        return jsonify({"teams": ["Australia", "India", "England", "South Africa", "New Zealand", "Pakistan", "West Indies", "Sri Lanka"]})
    elif sport == 'baseball':
        return jsonify({"teams": teams_baseball})
    return jsonify({"teams": ["Team A", "Team B"]})

@app.route('/api/predict/match', methods=['POST'])
def predict_match():
    data = request.json
    home = data.get('home_team')
    away = data.get('away_team')
    sport = data.get('sport', 'football')
    
    home_wins = 0
    away_wins = 0
    draws = 0

    if sport == 'football':
        if not df_foot.empty:
            h2h = df_foot[((df_foot['HomeTeam'] == home) & (df_foot['AwayTeam'] == away)) | 
                          ((df_foot['HomeTeam'] == away) & (df_foot['AwayTeam'] == home))]
            home_wins = len(h2h[(h2h['HomeTeam'] == home) & (h2h['FullTimeResult'] == 'H')]) + \
                        len(h2h[(h2h['AwayTeam'] == home) & (h2h['FullTimeResult'] == 'A')])
            away_wins = len(h2h[(h2h['HomeTeam'] == away) & (h2h['FullTimeResult'] == 'H')]) + \
                        len(h2h[(h2h['AwayTeam'] == away) & (h2h['FullTimeResult'] == 'A')])
            draws = len(h2h[h2h['FullTimeResult'] == 'D'])
        
        home_str = team_strength.get(home, 30)
        away_str = team_strength.get(away, 30)
        
        if (home_wins + away_wins + draws) == 0:
            total_sim = random.randint(10, 24)
            home_ratio = home_str / (home_str + away_str)
            home_wins = int(total_sim * home_ratio * 0.8)
            away_wins = int(total_sim * (1 - home_ratio) * 0.8)
            draws = total_sim - home_wins - away_wins
            
    elif sport == 'basketball':
        home_str = bball_strength.get(home, 50)
        away_str = bball_strength.get(away, 50)
        total_sim = random.randint(30, 45)
        home_ratio = home_str / (home_str + away_str)
        home_wins = int(total_sim * home_ratio)
        away_wins = total_sim - home_wins
        
    elif sport == 'cricket':
        home_str = cric_strength.get(home, 50)
        away_str = cric_strength.get(away, 50)
        total_sim = random.randint(15, 30)
        home_ratio = home_str / (home_str + away_str)
        home_wins = int(total_sim * home_ratio)
        away_wins = total_sim - home_wins
    elif sport == 'baseball':
        # Use multi-year weighted Pythagorean strength (all seasons considered)
        home_str = baseball_pred_2026.get(home, baseball_strength.get(home, 50))
        away_str = baseball_pred_2026.get(away, baseball_strength.get(away, 50))
        if not df_baseball.empty:
            inv_mlb = {v: k for k, v in MLB_TEAMS.items()}
            hc = inv_mlb.get(home, home)
            ac = inv_mlb.get(away, away)
            # H2H across ALL historical seasons
            h2h_df = df_baseball[
                ((df_baseball['HomeTeam'] == hc) & (df_baseball['VisitingTeam'] == ac)) |
                ((df_baseball['HomeTeam'] == ac) & (df_baseball['VisitingTeam'] == hc))
            ]
            home_wins = int(((h2h_df['HomeTeam'] == hc) & (h2h_df['HomeRunsScore'] > h2h_df['VisitorRunsScored'])).sum()) + \
                        int(((h2h_df['VisitingTeam'] == hc) & (h2h_df['VisitorRunsScored'] > h2h_df['HomeRunsScore'])).sum())
            away_wins = int(((h2h_df['HomeTeam'] == ac) & (h2h_df['HomeRunsScore'] > h2h_df['VisitorRunsScored'])).sum()) + \
                        int(((h2h_df['VisitingTeam'] == ac) & (h2h_df['VisitorRunsScored'] > h2h_df['HomeRunsScore'])).sum())
            draws = 0
        else:
            total_sim = random.randint(10, 20)
            home_ratio = home_str / (home_str + away_str)
            home_wins = int(total_sim * home_ratio)
            away_wins = total_sim - home_wins
            draws = 0
    else:
        home_str = 50
        away_str = 50

    diff = home_str - away_str
    home_advantage = 7.5
    
    base_home_prob = 1 / (1 + 10 ** (-(diff + home_advantage) / 40)) * 100
    base_away_prob = 100 - base_home_prob
    
    if sport == 'football':
        draw_prob = max(15, 30 - abs(diff) * 0.5) 
        home_prob = base_home_prob * (100 - draw_prob) / 100
        away_prob = base_away_prob * (100 - draw_prob) / 100
    elif sport == 'baseball':
        draw_prob = 0
        home_prob = base_home_prob
        away_prob = base_away_prob
    else:
        draw_prob = 0
        home_prob = base_home_prob
        away_prob = base_away_prob

    total_h2h = home_wins + away_wins + draws
    if total_h2h > 0:
        h2h_home_prob = (home_wins / total_h2h) * 100
        h2h_away_prob = (away_wins / total_h2h) * 100
        h2h_draw_prob = (draws / total_h2h) * 100
        
        home_prob = (home_prob * 0.6) + (h2h_home_prob * 0.4)
        away_prob = (away_prob * 0.6) + (h2h_away_prob * 0.4)
        draw_prob = (draw_prob * 0.6) + (h2h_draw_prob * 0.4)
        
        tot = home_prob + away_prob + draw_prob
        home_prob = (home_prob / tot) * 100
        away_prob = (away_prob / tot) * 100
        draw_prob = (draw_prob / tot) * 100

    return jsonify({
        "prediction": {
            "home_win_prob": round(home_prob, 1),
            "away_win_prob": round(away_prob, 1),
            "draw_prob": round(draw_prob, 1),
            "predicted_winner": home if home_prob > away_prob else away
        },
        "h2h": {
            "total_matches": total_h2h,
            "home_wins": home_wins,
            "away_wins": away_wins,
            "draws": draws
        }
    })

@app.route('/api/predict/mvp', methods=['GET'])
def predict_mvp():
    sport = request.args.get('sport', 'football')
    year = request.args.get('year', 'predict')
    
    if sport == 'basketball' and not df_bball.empty:
        df = df_bball.copy()
        if year != 'predict':
            # Filter by exact historical year
            df = df[df['season'] == int(year)]
            
        if df.empty:
            return jsonify({"mvp_candidates": []})
            
        df['pts'] = pd.to_numeric(df['pts'], errors='coerce').fillna(0)
        df['ast'] = pd.to_numeric(df['ast'], errors='coerce').fillna(0)
        df['trb'] = pd.to_numeric(df['trb'], errors='coerce').fillna(0)
        df['stl'] = pd.to_numeric(df['stl'], errors='coerce').fillna(0)
        df['blk'] = pd.to_numeric(df['blk'], errors='coerce').fillna(0)
        df['tov'] = pd.to_numeric(df['tov'], errors='coerce').fillna(0)
        
        df['mvp_score'] = (df['pts'] + 1.2*df['trb'] + 1.5*df['ast'] + 
                                 2*df['stl'] + 2*df['blk'] - 1.5*df['tov'])
        top_players = df.sort_values('mvp_score', ascending=False).head(5)
        
        total_score = top_players['mvp_score'].sum()
        
        mvps = []
        for i, row in top_players.iterrows():
            prob = (row['mvp_score'] / total_score) * 100
            team_name = NBA_TEAMS.get(row['team'], row['team'])
            mvps.append({
                "name": row['player'],
                "team": team_name,
                "stats": f"PTS: {row['pts']} | AST: {row['ast']} | TRB: {row['trb']}",
                "score": round(row['mvp_score'], 1),
                "probability": round(prob, 1) if year == 'predict' else "WINNER" if i==0 else "FINALIST"
            })
        return jsonify({"mvp_candidates": mvps})
        
    elif sport == 'football' and not df_foot.empty:
        return jsonify({"mvp_candidates": [
            {"name": "Kevin De Bruyne", "team": "Man City", "stats": "High Expected Goals/Assists", "probability": 38.5},
            {"name": "Erling Haaland", "team": "Man City", "stats": "Top Scorer Metric", "probability": 35.2},
            {"name": "Mo Salah", "team": "Liverpool", "stats": "Consistent Attacking Output", "probability": 16.4},
            {"name": "Bukayo Saka", "team": "Arsenal", "stats": "High Progression Passes", "probability": 9.9}
        ]})
        
    elif sport == 'f1':
        F1_HISTORY_MVP = {
            '2023': [
                {"name": "Max Verstappen", "team": "Red Bull Racing", "stats": "Wins: 19", "probability": "WINNER"},
                {"name": "Sergio Perez", "team": "Red Bull Racing", "stats": "Wins: 2", "probability": "FINALIST"},
                {"name": "Lewis Hamilton", "team": "Mercedes", "stats": "Podiums: 6", "probability": "FINALIST"},
                {"name": "Fernando Alonso", "team": "Aston Martin", "stats": "Podiums: 8", "probability": "FINALIST"}
            ],
            '2022': [
                {"name": "Max Verstappen", "team": "Red Bull Racing", "stats": "Wins: 15", "probability": "WINNER"},
                {"name": "Charles Leclerc", "team": "Ferrari", "stats": "Wins: 3", "probability": "FINALIST"},
                {"name": "Sergio Perez", "team": "Red Bull Racing", "stats": "Wins: 2", "probability": "FINALIST"},
                {"name": "George Russell", "team": "Mercedes", "stats": "Wins: 1", "probability": "FINALIST"}
            ],
            '2021': [
                {"name": "Max Verstappen", "team": "Red Bull Racing", "stats": "Wins: 10", "probability": "WINNER"},
                {"name": "Lewis Hamilton", "team": "Mercedes", "stats": "Wins: 8", "probability": "FINALIST"},
                {"name": "Valtteri Bottas", "team": "Mercedes", "stats": "Wins: 1", "probability": "FINALIST"},
                {"name": "Sergio Perez", "team": "Red Bull Racing", "stats": "Wins: 1", "probability": "FINALIST"}
            ],
            '2020': [
                {"name": "Lewis Hamilton", "team": "Mercedes", "stats": "Wins: 11", "probability": "WINNER"},
                {"name": "Valtteri Bottas", "team": "Mercedes", "stats": "Wins: 2", "probability": "FINALIST"},
                {"name": "Max Verstappen", "team": "Red Bull Racing", "stats": "Wins: 2", "probability": "FINALIST"},
                {"name": "Sergio Perez", "team": "Racing Point", "stats": "Wins: 1", "probability": "FINALIST"}
            ],
            '2019': [
                {"name": "Lewis Hamilton", "team": "Mercedes", "stats": "Wins: 11", "probability": "WINNER"},
                {"name": "Valtteri Bottas", "team": "Mercedes", "stats": "Wins: 4", "probability": "FINALIST"},
                {"name": "Max Verstappen", "team": "Red Bull Racing", "stats": "Wins: 3", "probability": "FINALIST"},
                {"name": "Charles Leclerc", "team": "Ferrari", "stats": "Wins: 2", "probability": "FINALIST"}
            ]
        }
        
        if year != 'predict' and year in F1_HISTORY_MVP:
            return jsonify({"mvp_candidates": F1_HISTORY_MVP[year]})
        else:
            return jsonify({"mvp_candidates": [
                {"name": "Max Verstappen", "team": "Red Bull", "stats": "Projected Wins: 19", "probability": 72.5},
                {"name": "Lando Norris", "team": "McLaren", "stats": "Projected Wins: 3", "probability": 15.3},
                {"name": "Charles Leclerc", "team": "Ferrari", "stats": "Projected Wins: 2", "probability": 8.0},
                {"name": "Lewis Hamilton", "team": "Mercedes", "stats": "Projected Podiums: 8", "probability": 4.2}
            ]})
        
    elif sport == 'cricket':
        return jsonify({"mvp_candidates": [
            {"name": "Virat Kohli", "team": "India", "stats": "Top Run Scorer Projection", "probability": 41.0},
            {"name": "Travis Head", "team": "Australia", "stats": "High Strike Rate", "probability": 29.5},
            {"name": "Jasprit Bumrah", "team": "India", "stats": "Lowest Economy", "probability": 18.2},
            {"name": "Ben Stokes", "team": "England", "stats": "All-rounder Impact", "probability": 11.3}
        ]})

    elif sport == 'baseball':
        is_predict = (year == 'predict' or year == '2026 (Predict)')

        if is_predict:
            # 2026 weighted projection
            src = baseball_pred_2026
            label = "2026 Projection"
        else:
            yr_int = int(year) if year.isdigit() else None
            season_s = baseball_season_data.get(yr_int, {})
            src = {s['full_name']: s['pyth'] for s in season_s.values()}
            label = f"MLB {year}"

        if not src:
            return jsonify({"mvp_candidates": []})

        sorted_teams = sorted(src.items(), key=lambda x: x[1], reverse=True)[:5]
        total_str = sum(s for _, s in sorted_teams) or 1
        candidates = []
        for i, (team, strength) in enumerate(sorted_teams):
            if is_predict:
                wins_est = int(162 * strength / 100)
                stat_str = f"Proj W: {wins_est} | Pyth%: {round(strength, 1)} | 3-yr weighted avg"
                prob = round((strength / total_str) * 100, 1)
            else:
                yr_int2 = int(year) if year.isdigit() else None
                s_data = baseball_season_data.get(yr_int2, {})
                inv = {v['full_name']: v for v in s_data.values()}
                td = inv.get(team, {})
                w = td.get('W', 0); l = td.get('L', 0)
                stat_str = f"W: {w} | L: {l} | Pyth%: {round(strength, 1)}"
                prob = "WINNER" if i == 0 else "FINALIST"
            candidates.append({
                "name": team,
                "team": label,
                "stats": stat_str,
                "probability": prob
            })
        return jsonify({"mvp_candidates": candidates})

    return jsonify({"mvp_candidates": []})

@app.route('/api/predict/table', methods=['GET'])
def predict_table():
    sport = request.args.get('sport', 'football')
    year = request.args.get('year', 'predict')
    
    if sport == 'football' and not df_foot.empty:
        if year != 'predict':
            # Compute ACTUAL historic table for this specific season
            df_season = df_foot[df_foot['Season'] == year]
            if not df_season.empty:
                t_stats = {}
                for idx, row in df_season.iterrows():
                    h, a = row['HomeTeam'], row['AwayTeam']
                    res = row['FullTimeResult']
                    h_g, a_g = row['FullTimeHomeGoals'], row['FullTimeAwayGoals']
                    
                    if h not in t_stats: t_stats[h] = {'played':0,'won':0,'drawn':0,'lost':0,'points':0,'gd':0}
                    if a not in t_stats: t_stats[a] = {'played':0,'won':0,'drawn':0,'lost':0,'points':0,'gd':0}
                    
                    t_stats[h]['played'] += 1
                    t_stats[a]['played'] += 1
                    t_stats[h]['gd'] += (h_g - a_g)
                    t_stats[a]['gd'] += (a_g - h_g)
                    
                    if res == 'H':
                        t_stats[h]['won'] += 1; t_stats[h]['points'] += 3
                        t_stats[a]['lost'] += 1
                    elif res == 'A':
                        t_stats[a]['won'] += 1; t_stats[a]['points'] += 3
                        t_stats[h]['lost'] += 1
                    else:
                        t_stats[h]['drawn'] += 1; t_stats[h]['points'] += 1
                        t_stats[a]['drawn'] += 1; t_stats[a]['points'] += 1
                
                table = []
                for t, s in t_stats.items():
                    s['team'] = t
                    table.append(s)
                table = sorted(table, key=lambda x: (x['points'], x['gd']), reverse=True)
                for i, r in enumerate(table): r['rank'] = i + 1
                return jsonify({"table": table})

        # Else Prediction
        table_dict = {t: {'played': 0, 'won': 0, 'drawn': 0, 'lost': 0, 'points': 0, 'gd': 0} for t in teams_foot}
        for team in teams_foot:
            str_val = team_strength.get(team, 30)
            w = int(38 * (str_val / 100) * 0.7)
            d = int(38 * 0.2)
            l = 38 - w - d
            pts = (w * 3) + d
            gd = int((w * 2.1) - (l * 1.5))
            table_dict[team] = {'team': team, 'played': 38, 'won': w, 'drawn': d, 'lost': l, 'points': pts, 'gd': gd}
            
        table = sorted(list(table_dict.values()), key=lambda x: (x['points'], x['gd']), reverse=True)[:20]
        for i, row in enumerate(table):
            row['rank'] = i + 1
        return jsonify({"table": table})
        
    elif sport == 'basketball' and not df_bball.empty:
        # Basketball Table Simulation
        if year != 'predict':
            df = df_bball.copy()
            df = df[df['season'] == int(year)]
                
            if df.empty:
                return jsonify({"table": []})
                
            t_stats = {}
            for team in df['team'].unique():
                if team not in NBA_TEAMS: continue
                f_name = NBA_TEAMS[team]
                team_pts = pd.to_numeric(df[df['team'] == team]['pts'], errors='coerce').sum()
                team_ast = pd.to_numeric(df[df['team'] == team]['ast'], errors='coerce').sum()
                team_trb = pd.to_numeric(df[df['team'] == team]['trb'], errors='coerce').sum()
                t_stats[f_name] = team_pts + team_ast + team_trb
                
            vals = list(t_stats.values())
            mean_val = np.mean(vals) if vals else 1
            std_val = np.std(vals) if vals else 1
            
            table_list = []
            for team, str_val in t_stats.items():
                z_score = (str_val - mean_val) / (std_val if std_val > 0 else 1)
                w = int(41 + (z_score * 12))
                w = max(12, min(73, w))
                l = 82 - w
                table_list.append({
                    "team": team, "played": 82, "won": w, "drawn": 0, "lost": l, "points": w, 
                    "gd": f"+{int((w-l)/2)}" if w > l else f"{int((w-l)/2)}"
                })
            table = sorted(table_list, key=lambda x: x['won'], reverse=True)
            for i, row in enumerate(table):
                row['rank'] = i + 1
            return jsonify({"table": table})

        # Else Predict
        table_dict = []
        for team in teams_bball:
            str_val = bball_strength.get(team, 50)
            z = (str_val - 50) / 15
            w = int(41 + (z * 12))
            w = max(12, min(73, w))
            l = 82 - w
            table_dict.append({
                "team": team, "played": 82, "won": w, "drawn": 0, "lost": l, "points": w, 
                "gd": f"+{int((w-l)/2)}" if w > l else f"{int((w-l)/2)}"
            })
        table = sorted(table_dict, key=lambda x: x['won'], reverse=True)
        for i, row in enumerate(table):
            row['rank'] = i + 1
        return jsonify({"table": table})
        
    elif sport == 'f1':
        F1_HISTORY_CONS = {
            '2023': [("Red Bull Racing", 860, 21), ("Mercedes", 409, 0), ("Ferrari", 406, 1), ("McLaren", 302, 0), ("Aston Martin", 280, 0), ("Alpine", 120, 0), ("Williams", 28, 0), ("RB", 25, 0), ("Sauber", 16, 0), ("Haas", 12, 0)],
            '2022': [("Red Bull Racing", 759, 17), ("Ferrari", 554, 4), ("Mercedes", 515, 1), ("Alpine", 173, 0), ("McLaren", 159, 0), ("Alfa Romeo", 55, 0), ("Aston Martin", 55, 0), ("Haas", 37, 0), ("AlphaTauri", 35, 0), ("Williams", 8, 0)],
            '2021': [("Mercedes", 613, 9), ("Red Bull Racing", 585, 11), ("Ferrari", 323, 0), ("McLaren", 275, 1), ("Alpine", 155, 1), ("AlphaTauri", 142, 0), ("Aston Martin", 77, 0), ("Williams", 23, 0), ("Alfa Romeo", 13, 0), ("Haas", 0, 0)],
            '2020': [("Mercedes", 573, 13), ("Red Bull Racing", 319, 2), ("McLaren", 202, 0), ("Racing Point", 195, 1), ("Renault", 181, 0), ("Ferrari", 131, 0), ("AlphaTauri", 107, 1), ("Alfa Romeo", 8, 0), ("Haas", 3, 0), ("Williams", 0, 0)],
            '2019': [("Mercedes", 739, 15), ("Ferrari", 504, 3), ("Red Bull Racing", 417, 3), ("McLaren", 145, 0), ("Renault", 91, 0), ("Toro Rosso", 85, 0), ("Racing Point", 73, 0), ("Alfa Romeo", 57, 0), ("Haas", 28, 0), ("Williams", 1, 0)]
        }
        
        y_key = year if (year != 'predict' and year in F1_HISTORY_CONS) else '2023'
        f1_teams = F1_HISTORY_CONS[y_key]
        
        table = []
        for i, (team, pts, wins) in enumerate(f1_teams):
            table.append({
                "team": team, "points": pts, "played": 22 if y_key != '2020' else 17, "won": wins, 
                "drawn": int(pts/40), "lost": int((22-wins)*0.15), "gd": "-"
            })
        table = sorted(table, key=lambda x: x['points'], reverse=True)
        for i, row in enumerate(table):
            row['rank'] = i + 1
        return jsonify({"table": table})
        
    elif sport == 'cricket':
        c_teams = ["Australia", "India", "England", "South Africa", "New Zealand", "Pakistan", "Sri Lanka", "West Indies"]
        table = []
        for team in c_teams:
            str_val = cric_strength.get(team, 50)
            if year != 'predict':
                str_val += random.randint(-20, 20) # Mock historic variance
                
            w = max(0, int(14 * (str_val / 100)))
            l = 14 - w
            pts = w * 2
            nrr = round(((str_val - 50) / 25), 2)
            table.append({
                "team": team, "played": 14, "won": w, "drawn": 0, "lost": l, "points": pts, "gd": f"{nrr:+.2f}"
            })
        table = sorted(table, key=lambda x: (x['points'], float(x['gd'])), reverse=True)
        for i, row in enumerate(table):
            row['rank'] = i + 1
        return jsonify({"table": table})

    elif sport == 'baseball':
        is_predict = (year == 'predict' or year == '2026 (Predict)')

        if is_predict:
            src_pyth = baseball_pred_2026
            label = "2026 (Projection)"
        else:
            yr_int = int(year) if (year and year.isdigit()) else None
            season_s = baseball_season_data.get(yr_int, {})
            src_pyth = {s['full_name']: s['pyth'] for s in season_s.values()}
            label = year

        if not src_pyth:
            return jsonify({"table": []})

        table = []
        for team, pyth in src_pyth.items():
            if is_predict:
                wins   = int(162 * pyth / 100)
                games  = 162
            else:
                yr_int2 = int(year) if (year and year.isdigit()) else None
                s_data = baseball_season_data.get(yr_int2, {})
                inv    = {v['full_name']: v for v in s_data.values()}
                td     = inv.get(team, {})
                wins   = td.get('W', int(162 * pyth / 100))
                games  = td.get('G', 162)
            losses = games - wins
            rd = round((pyth - 50) * 2, 1)
            table.append({
                "team":   team,
                "played": games,
                "won":    wins,
                "drawn":  0,
                "lost":   losses,
                "points": wins,
                "gd":     f"{rd:+.1f}"
            })
        table = sorted(table, key=lambda x: x['won'], reverse=True)
        for i, row in enumerate(table):
            row['rank'] = i + 1
        return jsonify({"table": table})

    return jsonify({"table": []})

if __name__ == '__main__':
    app.run(debug=True, port=5000, host='0.0.0.0', use_reloader=False)
