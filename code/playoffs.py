import random
import json
import os
from utils import gen_score, load_playoff_summary, play_audio_clip, show_image
from openpyxl.worksheet.worksheet import Worksheet
from teams import all_teams


def simulate_game(team1, team2):
    t1_score = gen_score(team1, team2)
    t2_score = gen_score(team2, team1)
    while t1_score == t2_score:
        t1_score += random.choice([3, 7])
        t2_score += random.choice([3, 7])
    winner = team1 if t1_score > t2_score else team2
    return {
        "winner": winner,
        "matchup": f"{team1.name} vs {team2.name}",
        "score": f"{t1_score}-{t2_score}"
    }


def interactive_game(team1, team2, round_name):
    print(f"\n🏈 {round_name.upper()}: {team1.name} vs. {team2.name}")
    bears = team1 if team1.name == "Chicago Bears" else team2
    opponent = team2 if bears == team1 else team1

    pep = input("Do you want to give a pep talk? (y/n): ").strip().lower()
    original = (bears.offense, bears.defense, bears.luck)
    if pep == 'y':
        bears.offense += 1
        bears.defense += 1
        bears.luck += random.choice([0, 1, 2])
        print("You gave an inspiring pep talk!")

    b_score = gen_score(bears, opponent)
    o_score = gen_score(opponent, bears)
    while b_score == o_score:
        b_score += random.choice([3, 7])
        o_score += random.choice([3, 7])

    bears.offense, bears.defense, bears.luck = original

    print(f"Final Score: Bears {b_score} - {o_score} {opponent.name}")
    print("Outcome:", "WIN!" if b_score > o_score else "LOSS.")

    winner = bears if b_score > o_score else opponent
    score_str = f"{b_score}-{o_score}" if bears == team1 else f"{o_score}-{b_score}"
    return {
        "winner": winner,
        "matchup": f"{team1.name} vs {team2.name}",
        "score": score_str
    }


def get_playoff_seeds(all_teams, conference):
    teams = [t for t in all_teams.values() if t.conference == conference]

    # Step 1: Find top team from each division
    divisions = {}
    for team in teams:
        key = team.division
        if key not in divisions or team.wins > divisions[key].wins:
            divisions[key] = team
        elif team.wins == divisions[key].wins:
            if team.losses < divisions[key].losses:
                divisions[key] = team

    division_winners = list(divisions.values())

    # Step 2: Remaining best 3 teams as wild cards
    remaining = [t for t in teams if t.name not in [d.name for d in division_winners]]
    wild_cards = sorted(remaining, key=lambda t: (-t.wins, t.losses))[:3]

    # Step 3: Rank all 7 by win-loss record for seeding
    final_seeds = division_winners + wild_cards
    sorted_seeds = sorted(final_seeds, key=lambda t: (-t.wins, t.losses))

    return {i + 1: team for i, team in enumerate(sorted_seeds)}


def run_playoffs_with_return(all_teams, wb, interactive=True):
    sheet = None
    if wb:
        if "Playoffs" in wb.sheetnames:
            sheet = wb["Playoffs"]
            wb.remove(sheet)
        sheet = wb.create_sheet("Playoffs")
        sheet.append(["Round", "Matchup", "Score", "Winner"])

    playoff_log = []

    try:
        with open("ai_outputs/scenario_map.json") as f:
            SCENARIO_MAP = json.load(f)
    except Exception as e:
        SCENARIO_MAP = {}
        print(f"(Failed to load scenario_map.json: {e})")

    def record_result(round_name, team1, team2):
        bears_in_game = "Chicago Bears" in [team1.name, team2.name]
        if interactive and bears_in_game:
            result = interactive_game(team1, team2, round_name)
        else:
            result = simulate_game(team1, team2)

        if sheet:
            sheet.append([round_name, result["matchup"], result["score"], result["winner"].name])

        if bears_in_game and interactive:
            outcome = "win" if result["winner"].name == "Chicago Bears" else "loss"
            print(f"\n📘 {round_name.capitalize()} Summary:")
            print(load_playoff_summary(round_name.lower(), outcome))

            # Play audio
            audio_path = SCENARIO_MAP.get("playoff_audio", {}).get(round_name.lower(), {}).get(outcome)
            if audio_path and os.path.exists(audio_path):
                play_audio_clip(audio_path)
            else:
                print(f"(No audio clip found for {round_name.lower()} - {outcome})")

            # Show image
            image_path = SCENARIO_MAP.get("playoff_images", {}).get(round_name.lower(), {}).get(outcome)
            if image_path and os.path.exists(image_path):
                show_image(image_path)
            else:
                print(f"(No playoff image found for {round_name.lower()} - {outcome})")

            playoff_log.append((round_name.lower(), outcome))

        return result

    # Wildcard → Divisional → Conference → Super Bowl flow
    seeds = get_playoff_seeds(all_teams, "NFC")
    afc_seeds = get_playoff_seeds(all_teams, "AFC")

    # Wildcard Round
    wc_matchups = [(2, 7), (3, 6), (4, 5)]
    wc_winners = []
    for s1, s2 in wc_matchups:
        result = record_result("Wildcard", seeds[s1], seeds[s2])
        wc_winners.append(result["winner"])
    if sheet: sheet.append([])

    # Divisional Round
    divisional_winners = []
    seed1 = seeds[1]
    wc_sorted = sorted(wc_winners, key=lambda t: (t.wins, -t.losses))
    lowest = wc_sorted[0]
    others = wc_sorted[1:]
    result1 = record_result("Divisional", seed1, lowest)
    result2 = record_result("Divisional", others[0], others[1])
    divisional_winners.extend([result1["winner"], result2["winner"]])
    if sheet: sheet.append([])

    # Conference
    result = record_result("Conference", divisional_winners[0], divisional_winners[1])
    nfc_champ = result["winner"]
    if sheet: sheet.append([])

    # Super Bowl
    afc_champ = afc_seeds[1]
    sb_result = record_result("Superbowl", nfc_champ, afc_champ)
    sb_winner = sb_result["winner"]
    if sheet: sheet.append(["🏆 Champion", sb_winner.name])

    print("✅ Playoffs complete. Super Bowl Champion:", sb_winner.name)
    return playoff_log


def run_playoffs(all_teams, wb):
    run_playoffs_with_return(all_teams, wb, interactive=False)