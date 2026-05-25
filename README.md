# Football AI Predictor

A simple Streamlit app that predicts football match outcomes using historical Premier League match data.

## About

This project demonstrates a lightweight predictive dashboard built with Streamlit and pandas. It uses real match statistics from the 2024/2025 season to compute:

- home and away team selection
- expected score estimate
- historical team performance statistics
- head-to-head summary
- dataset preview

## Files

- `app/app.py` - main Streamlit application
- `data/football_matches_2024_2025.csv` - match dataset used for predictions
- `notebook/1_data_exploration.ipynb` - analysis notebook for exploring the dataset

## Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/<your-username>/football-ai-predictor.git
   cd football-ai-predictor
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Run the app:

   ```bash
   streamlit run app/app.py
   ```

## Usage

- Select the home team and away team from the dropdown menus.
- Click `Predict Result` to view the prediction and expected score.
- Expand the dataset preview to inspect the raw data.

## Notes

- The prediction uses historical home/away goal averages and head-to-head results when available.
- This app is designed for demo and portfolio purposes, not for production betting.
