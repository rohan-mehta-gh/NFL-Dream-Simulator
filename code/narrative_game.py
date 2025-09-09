from teams import all_teams
from utils import gen_score as simulate_score, load_summary, load_playoff_summary, play_video_clip
from playoffs import run_playoffs_with_return
from openpyxl import load_workbook
import random
import json
import os

def generate_narrative_flavor(bears_score, opponent_score, opponent):
    if bears_score > opponent_score:
        return f"The Bears outplayed the {opponent} with grit and determination."
    else:
        return f"The Bears struggled against the {opponent} and fell short."

def narrative_game_loop():
    filename = "season_results.xlsx"
    wb = load_workbook(filename)

    # Reset Bears_Season
    if "Bears_Season" in wb.sheetnames:
        del wb["Bears_Season"]
    sheet = wb.create_sheet("Bears_Season", 0)
    sheet.append(["Week", "Opponent", "Location", "Bears Score", "Opponent Score", "Result", "Record"])

    schedule = [
        "Detroit Lions", "Green Bay Packers", "Minnesota Vikings", "Dallas Cowboys",
        "New York Giants", "Cleveland Browns", "Pittsburgh Steelers", "New Orleans Saints",
        "Detroit Lions", "Green Bay Packers", "Minnesota Vikings", "Philadelphia Eagles",
        "Washington Commanders", "Baltimore Ravens", "Cincinnati Bengals", "San Francisco 49ers", 
        "Las Vegas Raiders"
    ]

    bears = all_teams["Chicago Bears"]
    bears.wins = 0
    bears.losses = 0
    bears.games_played = 0

    for week, opponent_name in enumerate(schedule, start=1):
        opponent = all_teams[opponent_name]
        bears.games_played += 1
        opponent.games_played += 1

        print(f"\n=== WEEK {week}: Chicago Bears vs. {opponent.name} ===")
        pep = input("Do you want to give a pep talk? (y/n): ").strip().lower()

        original_offense = bears.offense
        original_defense = bears.defense
        original_luck = bears.luck

        if pep == 'y':
            bears.offense += 1
            bears.defense += 1
            bears.luck += random.choice([0, 1, 2])
            print("You gave an inspiring pep talk!")

        bears_score = simulate_score(bears, opponent)
        opp_score = simulate_score(opponent, bears)

        bears.offense = original_offense
        bears.defense = original_defense
        bears.luck = original_luck

        while bears_score == opp_score:
            bears_score += random.choice([3, 7])
            opp_score += random.choice([3, 7])

        result = "W" if bears_score > opp_score else "L"
        if result == "W":
            bears.wins += 1
            opponent.losses += 1
        else:
            bears.losses += 1
            opponent.wins += 1

        location = "Home" if week <= 8 else "Away"
        record = f"{bears.wins}-{bears.losses}"

        print(f"\nFinal Score: Bears {bears_score} - {opp_score} {opponent.name}")
        print("Outcome:", "WIN!" if result == "W" else "LOSS.")
        print(generate_narrative_flavor(bears_score, opp_score, opponent.name))

        # Load and show summary
        summary_key = "win" if result == "W" else "loss"
        print("\nGame Summary:")
        print(load_summary(week, summary_key))

        sheet.append([week, opponent.name, location, bears_score, opp_score, result, record])

        if week % 3 == 0:
            choice = input("\nTraining session! Improve (o)ffense or (d)efense? ").strip().lower()
            if choice == 'o':
                bears.offense += 1
                print("Offense permanently improved!")
            elif choice == 'd':
                bears.defense += 1
                print("Defense permanently improved!")

        print(f"Current Record: {record}")
        input("Press Enter to continue...")

    print("\n=== REGULAR SEASON COMPLETE ===")
    print(f"Bears Record: {bears.wins}-{bears.losses}")

    if "Final_Standings" in wb.sheetnames:
        del wb["Final_Standings"]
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

    print("\n=== PLAYOFFS BEGIN ===")
    if "Playoffs" in wb.sheetnames:
        del wb["Playoffs"]

    results = run_playoffs_with_return(all_teams, wb, interactive=True)

    # 🎥 Play recap video at end
    try:
        with open("ai_outputs/scenario_map.json") as f:
            mapping = json.load(f)

        if bears.wins + bears.losses < 17:
            print("(Incomplete season — no recap video.)")
        elif any(log[0] == "superbowl" and log[1] == "win" for log in results):
            outcome = "won_superbowl"
        elif any(log[0] in ["wildcard", "divisional", "conference"] for log in results):
            outcome = "lost_in_playoffs"
        else:
            outcome = "missed_playoffs"

        path = mapping.get("season_outcome", {}).get(outcome)
        if path and os.path.exists(path):
            print(f"\n🎥 Playing season recap: {outcome.replace('_', ' ').title()}")
            play_video_clip(path)
        else:
            print(f"(No recap video found for outcome: {outcome})")
    except Exception as e:
        print(f"(Error loading season recap video: {e})")

    wb.save(filename)
    print(f"\n✅ Narrative season and updated playoffs saved to {filename}")
