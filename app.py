from flask import Flask, render_template, abort
from nba_api.stats.endpoints import scoreboardv2, boxscoresummaryv2
from nba_api.stats.static import teams
import pandas as pd
import time
import pytz
from datetime import datetime, timedelta

app = Flask(__name__)

nba_teams = {team['id']: team['full_name'] for team in teams.get_teams()}

def get_nba_data(date_obj):
    date_str = date_obj.strftime('%m/%d/%Y')
    try:
        scoreboard = scoreboardv2.ScoreboardV2(game_date=date_str)
        return scoreboard.line_score.get_data_frame(), date_str
    except Exception as e:
        print(f"Ошибка API: {e}")
        return pd.DataFrame(), date_str


@app.route('/')
def index():
    
    target_date = datetime.now() - timedelta(days=1)

    date_str = target_date.strftime('%m/%d/%Y')
    scoreboard = scoreboardv2.ScoreboardV2(game_date=date_str)
    header_df = scoreboard.game_header.get_data_frame()
    line_score_df = scoreboard.line_score.get_data_frame()

    games = []
    if not header_df.empty:
        for i, header_row in header_df.iterrows():
            game_id = header_row['GAME_ID']
            status = header_row['GAME_STATUS_TEXT']
            team_data = line_score_df[line_score_df['GAME_ID'] == game_id]

            if len(team_data) >= 2:
                visitor = team_data.iloc[0]
                home = team_data.iloc[1]

                games.append({
                    'game_id': game_id,
                    'status': status.strip(),
                    'visitor_team': nba_teams.get(visitor['TEAM_ID'], visitor['TEAM_ABBREVIATION']),
                    'visitor_score': int(visitor['PTS']) if pd.notnull(visitor['PTS']) else 0,
                    'home_team': nba_teams.get(home['TEAM_ID'], home['TEAM_ABBREVIATION']),
                    'home_score': int(home['PTS']) if pd.notnull(home['PTS']) else 0,
                })


    return render_template('index.html', games=games, date=target_date)
    
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)