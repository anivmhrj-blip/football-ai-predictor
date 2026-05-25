import os

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Football Predictor", layout="centered")
st.title("⚽ Football Match Predictor")

BASE_DIR = os.path.dirname(__file__)
file_path = os.path.abspath(
    os.path.join(BASE_DIR, "..", "data", "football_matches_2024_2025.csv")
)

if not os.path.exists(file_path):
    st.error("❌ Dataset not found!")
    st.write("Expected path:", file_path)
    st.stop()

@st.cache_data
def load_data(path):
    df = pd.read_csv(path)
    return df

# Load dataset
df = load_data(file_path)

possible_home_cols = [
    "HomeTeam",
    "home_team",
    "Home",
    "home",
    "team_home"
]

possible_away_cols = [
    "AwayTeam",
    "away_team",
    "Away",
    "away",
    "team_away"
]

home_col = None
away_col = None

for col in possible_home_cols:
    if col in df.columns:
        home_col = col
        break

for col in possible_away_cols:
    if col in df.columns:
        away_col = col
        break

if home_col is None or away_col is None:
    st.error("❌ Could not detect team columns automatically")
    st.write("Check the dataset columns above")
    st.stop()

teams = sorted(
    set(df[home_col].dropna().unique()) |
    set(df[away_col].dropna().unique())
)

# Use available score columns when present.
home_score_col = "fulltime_home" if "fulltime_home" in df.columns else None
away_score_col = "fulltime_away" if "fulltime_away" in df.columns else None
match_result_col = "match_outcome" if "match_outcome" in df.columns else None

if home_score_col is None or away_score_col is None:
    st.error("❌ Required score columns are missing from the dataset")
    st.stop()

avg_home_goals = df[home_score_col].mean()
avg_away_goals = df[away_score_col].mean()

@st.cache_data
def get_team_summary(team: str) -> dict:
    home_matches = df[df[home_col] == team]
    away_matches = df[df[away_col] == team]

    home_goals_for = home_matches[home_score_col].mean() if len(home_matches) else avg_home_goals
    home_goals_against = home_matches[away_score_col].mean() if len(home_matches) else avg_away_goals
    away_goals_for = away_matches[away_score_col].mean() if len(away_matches) else avg_away_goals
    away_goals_against = away_matches[home_score_col].mean() if len(away_matches) else avg_home_goals

    if match_result_col is not None:
        home_wins = (home_matches[match_result_col] == "Home Win").sum()
        away_wins = (away_matches[match_result_col] == "Away Win").sum()
        draws = (
            (home_matches[match_result_col] == "Draw").sum()
            + (away_matches[match_result_col] == "Draw").sum()
        )
        total_matches = len(home_matches) + len(away_matches)
        win_rate = (home_wins + away_wins) / total_matches if total_matches else 0
    else:
        home_wins = away_wins = draws = total_matches = 0
        win_rate = 0

    return {
        "home_games": len(home_matches),
        "away_games": len(away_matches),
        "home_goals_for": home_goals_for,
        "home_goals_against": home_goals_against,
        "away_goals_for": away_goals_for,
        "away_goals_against": away_goals_against,
        "win_rate": win_rate,
        "home_wins": home_wins,
        "away_wins": away_wins,
        "draws": draws,
        "total_matches": total_matches,
    }

@st.cache_data
def get_head_to_head(home: str, away: str) -> dict:
    home_home = df[(df[home_col] == home) & (df[away_col] == away)]
    away_home = df[(df[home_col] == away) & (df[away_col] == home)]

    home_wins = 0
    away_wins = 0
    draws = 0

    if match_result_col is not None:
        home_wins = (home_home[match_result_col] == "Home Win").sum() + (
            away_home[match_result_col] == "Away Win"
        ).sum()
        away_wins = (home_home[match_result_col] == "Away Win").sum() + (
            away_home[match_result_col] == "Home Win"
        ).sum()
        draws = (
            (home_home[match_result_col] == "Draw").sum()
            + (away_home[match_result_col] == "Draw").sum()
        )

    return {
        "history_games": len(home_home) + len(away_home),
        "home_wins": home_wins,
        "away_wins": away_wins,
        "draws": draws,
    }

def predict_match(home: str, away: str) -> tuple[str, str]:
    home_summary = get_team_summary(home)
    away_summary = get_team_summary(away)
    matchup = get_head_to_head(home, away)

    home_expected = (
        home_summary["home_goals_for"] + away_summary["away_goals_against"]
    ) / 2 + 0.2
    away_expected = (
        away_summary["away_goals_for"] + home_summary["home_goals_against"]
    ) / 2
    goal_diff = home_expected - away_expected

    if matchup["history_games"] >= 1:
        if matchup["home_wins"] > matchup["away_wins"]:
            prediction = "🏠 Home Win"
        elif matchup["away_wins"] > matchup["home_wins"]:
            prediction = "✈️ Away Win"
        else:
            prediction = "🤝 Draw"
    else:
        if goal_diff > 0.35:
            prediction = "🏠 Home Win"
        elif goal_diff < -0.35:
            prediction = "✈️ Away Win"
        else:
            prediction = "🤝 Draw"

    expected_score = f"{home_expected:.1f} - {away_expected:.1f}"
    return prediction, expected_score

st.write("## Select Teams")

with st.form("prediction_form"):
    home_team = st.selectbox("🏠 Home Team", teams, index=0)
    away_team = st.selectbox("✈️ Away Team", teams, index=1 if len(teams) > 1 else 0)
    submit_button = st.form_submit_button("Predict Result")

if submit_button:
    if home_team == away_team:
        st.error("⚠️ Please select different home and away teams.")
    else:
        prediction, expected_score = predict_match(home_team, away_team)

        st.success(f"Prediction: {prediction}")
        st.write(f"🔢 Expected score: {expected_score}")

        home_summary = get_team_summary(home_team)
        away_summary = get_team_summary(away_team)
        h2h_summary = get_head_to_head(home_team, away_team)

        st.write("### Match Details")
        st.write(f"🏠 Home Team: {home_team}")
        st.write(f"✈️ Away Team: {away_team}")

        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            st.write("#### Home Team Stats")
            st.write(f"Home games: {home_summary['home_games']}")
            st.write(f"Avg home goals for: {home_summary['home_goals_for']:.2f}")
            st.write(f"Avg home goals against: {home_summary['home_goals_against']:.2f}")
            st.write(f"Overall win rate: {home_summary['win_rate']:.2%}")
        with col2:
            st.write("#### Away Team Stats")
            st.write(f"Away games: {away_summary['away_games']}")
            st.write(f"Avg away goals for: {away_summary['away_goals_for']:.2f}")
            st.write(f"Avg away goals against: {away_summary['away_goals_against']:.2f}")
            st.write(f"Overall win rate: {away_summary['win_rate']:.2%}")

        st.write("#### Head-to-Head")
        st.write(f"Total games: {h2h_summary['history_games']}")
        st.write(f"Home wins: {h2h_summary['home_wins']}")
        st.write(f"Away wins: {h2h_summary['away_wins']}")
        st.write(f"Draws: {h2h_summary['draws']}")

with st.expander("📊 Preview Dataset"):
    st.dataframe(df.head())
