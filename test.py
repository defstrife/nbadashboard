from nba_api.stats.endpoints import scoreboardv2
from datetime import datetime, timedelta
import pandas as pd

def get_yesterdays_games():
    #today = datetime.now().strftime('%m/%d/%Y')
    yesterday = (datetime.now() - timedelta(days=1)).strftime('%m/%d/%Y')
    scoreboard = scoreboardv2.ScoreboardV2(game_date=yesterday)
    
    
    games_df = scoreboard.get_data_frames()[0]
    
    if games_df.empty:
        return f"На сегодня ({yesterday}) матчей не запланировано."

    print(f"--- Расписание матчей NBA на {yesterday} ---")
    
    
    for index, row in games_df.iterrows():
        game_id = row['GAME_ID']
        home_team = row['HOME_TEAM_ID'] # Можно сопоставить с названиями через static
        away_team = row['VISITOR_TEAM_ID']
        status = row['GAME_STATUS_TEXT'] 
        line_score = scoreboard.get_data_frames()[1]
        
        
        game_data = line_score[line_score['GAME_ID'] == game_id]
        
        team1 = game_data.iloc[0]
        team2 = game_data.iloc[1] 

        print(f"{team1['TEAM_ABBREVIATION']} vs {team2['TEAM_ABBREVIATION']}")
        print(f"Статус/Время: {status}")
        print(f"Счет: {team1['PTS']} - {team2['PTS']}")
        print("-" * 30)

if __name__ == "__main__":
    try:
        get_yesterdays_games()
    except Exception as e:
        print(f"Ошибка при получении данных: {e}")