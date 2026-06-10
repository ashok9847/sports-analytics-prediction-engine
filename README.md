# 🏆 Sports Analytics Prediction Engine

> A full-stack data analytics and machine learning web application for multi-sport outcome prediction — covering **Football (EPL)**, **Basketball (NBA)**, **Cricket (T20)**, **Formula 1**, and **Baseball (MLB 1871–2025)**.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-2.0%2B-black?logo=flask)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-green?logo=pandas)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange?logo=scikit-learn)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 📊 Project Overview

This project is a **sports prediction analytics platform** built with Flask (Python backend) and a dynamic HTML/CSS/JS frontend. It processes real historical sports datasets to generate:

- **Match outcome probabilities** (Win/Loss/Draw)
- **Season league table predictions**
- **MVP/Top performer projections**
- **Head-to-head (H2H) historical analysis**
- **Multi-year weighted Pythagorean expectation models** (Baseball)

---

## 🏅 Sports Covered

| Sport | Dataset | Model |
|---|---|---|
| ⚽ Football (EPL) | Historical EPL match results | Strength-based Elo + H2H |
| 🏀 Basketball (NBA) | NBA Player Totals (all seasons) | Z-score normalized strength |
| 🏏 Cricket (T20) | T20 International results | Win-rate strength model |
| 🏎️ Formula 1 | F1 race results (2019–2023) | Historical constructor standings |
| ⚾ Baseball (MLB) | Retrosheet gamelogs (1871–2025) | Pythagorean Expectation (3-yr weighted) |

---

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/sports-analytics-prediction-engine.git
cd sports-analytics-prediction-engine
```

### 2. Create a Virtual Environment
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Mac/Linux
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python app.py
```

### 5. Open in Browser
```
http://127.0.0.1:5000
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/seasons?sport=football` | Get available seasons for a sport |
| GET | `/api/teams?sport=basketball` | Get available teams for a sport |
| POST | `/api/predict/match` | Predict match outcome |
| GET | `/api/predict/mvp?sport=cricket&year=predict` | Get MVP/top performer predictions |
| GET | `/api/predict/table?sport=f1&year=2023` | Get league/standings table |

### Example — Match Prediction Request
```json
POST /api/predict/match
{
  "sport": "football",
  "home_team": "Arsenal",
  "away_team": "Chelsea"
}
```

### Example — Response
```json
{
  "prediction": {
    "home_win_prob": 54.2,
    "away_win_prob": 26.8,
    "draw_prob": 19.0,
    "predicted_winner": "Arsenal"
  },
  "h2h": {
    "total_matches": 42,
    "home_wins": 18,
    "away_wins": 14,
    "draws": 10
  }
}
```

---

## 🗂️ Project Structure

```
sports-analytics-prediction-engine/
│
├── app.py                   ← Flask backend (routes + ML logic)
├── requirements.txt         ← Python dependencies
├── README.md
│
├── templates/
│   └── index.html           ← Frontend UI (HTML/CSS/JS)
│
├── static/                  ← Static assets (CSS, JS, images)
│
├── football/                ← EPL dataset (epl_final.csv)
├── basketball/              ← NBA Player Totals dataset
├── cricket/                 ← T20 match results
├── f1/                      ← F1 race results
├── bsaeball/                ← MLB Retrosheet gamelogs (1871–2025)
│
└── src/                     ← Modular ML source code
    ├── config.py
    ├── data/                ← Sport-specific data modules
    ├── models/              ← ML model training
    ├── utils/               ← Helper functions
    └── visualization/       ← Chart generation
```

---

## 🧠 Prediction Methodology

### Football / Cricket / Basketball
- Computes **team strength** from historical win rates
- Applies **Elo-style probability formula**: `P = 1 / (1 + 10^(-(diff + home_adv) / 40))`
- Blends **model probability (60%)** with **H2H record (40%)**

### Baseball (MLB)
- Uses **Pythagorean Expectation**: `WinPct = RS² / (RS² + RA²)`
- Computes **3-year weighted average** (50% most recent, 30% prior, 20% two years back)
- Full historical H2H lookup across all 155 seasons (1871–2025)

---

## 📈 Key Features

- ✅ Real dataset-driven predictions (not simulated)
- ✅ Historical season lookup (view actual past standings)
- ✅ Future season projections
- ✅ Interactive web UI — no setup needed for end users
- ✅ REST API — can be integrated with any frontend
- ✅ Modular codebase — easy to add new sports

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.8+, Flask |
| Data Processing | Pandas, NumPy |
| Machine Learning | scikit-learn |
| Visualization | Matplotlib, Seaborn |
| Frontend | HTML5, CSS3, JavaScript |

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 👤 Author

**Ashok Aryal**  
Data Analytics & Machine Learning  
[GitHub](https://github.com/YOUR_USERNAME)
