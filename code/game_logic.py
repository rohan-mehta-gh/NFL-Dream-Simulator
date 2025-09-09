# game_logic.py

import random
import os
from openpyxl import Workbook
from teams import all_teams
from background_sim import simulate_background_games
from excel_logger import log_background_results_to_excel
from playoffs import run_playoffs
from utils import gen_score  # ⬅️ updated import

def run_full_simulation():
    filename = "season_results.xlsx"
    dir_name = os.path.dirname(filename)
    if dir_name:
        os.makedirs(dir_name, exist_ok=True)
    if os.path.exists(filename):
        os.remove(filename)

    wb = Workbook()
    sheet = wb.active
    sheet.title = "Bears_Season"
    sheet.append(["Week", "Opponent", "Location", "Bears Score", "Opponent Score", "Result", "Record"])

    bears = all_teams["Chicago Bears"]

    home_games = [
        "Detroit Lions", "Green Bay Packers", "Minnesota Vikings", "Dallas Cowboys", 
        "New York Giants", "Cleveland Browns", "Pittsburgh Steelers", "New Orleans Saints"
    ]
    away_games = [
        "Detroit Lions", "Green Bay Packers", "Minnesota Vikings", "Philadelphia Eagles", 
        "Washington Commanders", "Baltimore Ravens", "Cincinnati Bengals", "San Francisco 49ers", 
        "Las Vegas Raiders"
    ]
    schedule = home_games + away_games

    for week, opponent_name in enumerate(schedule, 1):
        opponent = all_teams[opponent_name]

        bears_score = gen_score(bears, opponent)
        opponent_score = gen_score(opponent, bears)

        while bears_score == opponent_score:
            bears_score += random.choice([3, 7])
            opponent_score += random.choice([3, 7])
            bears_score = min(bears_score, 70)
            opponent_score = min(opponent_score, 70)

        if bears_score > opponent_score:
            result = "W"
            bears.wins += 1
            opponent.losses += 1
        else:
            result = "L"
            bears.losses += 1
            opponent.wins += 1

        bears.games_played += 1
        opponent.games_played += 1

        location = "Home" if week <= 8 else "Away"
        record = f"{bears.wins}-{bears.losses}"

        sheet.append([week, opponent.name, location, bears_score, opponent_score, result, record])

        background_results = simulate_background_games(all_teams, exclude_teams=["Chicago Bears", opponent_name])
        log_background_results_to_excel(background_results, week, wb)

    standings_sheet = wb.create_sheet("Final_Standings")
    standings_sheet.append(["Conference", "Division", "Team", "Wins", "Losses", "Games Played"])

    sorted_teams = sorted(
        all_teams.values(),
        key=lambda t: (t.conference, t.division, -t.wins, t.losses)
    )

    last_conf = ""
    last_div = ""

    for team in sorted_teams:
        if team.conference != last_conf:
            standings_sheet.append([])
            standings_sheet.append([f"{team.conference} Conference"])
            last_conf = team.conference
            last_div = ""

        if team.division != last_div:
            standings_sheet.append([f"{team.division} Division"])
            last_div = team.division

        standings_sheet.append(["", "", team.name, team.wins, team.losses, team.games_played])

    run_playoffs(all_teams, wb)
    wb.save(filename)

    print(f"✅ Simulation complete. Bears final record: {bears.wins}-{bears.losses}")
    print(f"🏆 Results saved to {filename}")

if __name__ == "__main__":
    run_full_simulation()
