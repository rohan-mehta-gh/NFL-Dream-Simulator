import random

def generate_score(team):
    score = 0
    for _ in range(random.randint(3, 10)):
        score += random.choice([2, 3, 7])
    return score

def simulate_background_games(teams_dict, exclude_teams):
    games_played = []
    used = set(exclude_teams)

    available_teams = [
        team for name, team in teams_dict.items()
        if name not in used and team.games_played < 17
    ]

    random.shuffle(available_teams)

    while len(available_teams) >= 2:
        team1 = available_teams.pop()
        team2 = available_teams.pop()

        score1 = generate_score(team1)
        score2 = generate_score(team2)

        while score1 == score2:
            score1 += random.choice([3, 7])

        winner = team1 if score1 > score2 else team2
        loser = team2 if winner == team1 else team1
        winner.wins += 1
        loser.losses += 1
        team1.games_played += 1
        team2.games_played += 1

        games_played.append((team1.name, score1, team2.name, score2, winner.name))

    return games_played

