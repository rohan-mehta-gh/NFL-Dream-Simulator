class Team:
    def __init__(self, name, offense, defense, luck, conference, division):
        self.name = name
        self.offense = offense
        self.defense = defense
        self.luck = luck
        self.wins = 0
        self.losses = 0
        self.games_played = 0
        self.conference = conference
        self.division = division

    def __repr__(self):
        return f"{self.name} (W:{self.wins}, L:{self.losses})"

# Sample: "NFC", "North"
all_teams = {

    #NFC North
    "Chicago Bears": Team("Chicago Bears", 6, 7, 5, "NFC", "North"),
    "Green Bay Packers": Team("Green Bay Packers", 8, 7, 6, "NFC", "North"),
    "Detroit Lions": Team("Detroit Lions", 7, 6, 5, "NFC", "North"),
    "Minnesota Vikings": Team("Minnesota Vikings", 6, 6, 6, "NFC", "North"),

    #NFC East
    "Dallas Cowboys": Team("Dallas Cowboys", 8, 7, 6, "NFC", "East"),
    "New York Giants": Team("New York Giants", 6, 5, 5, "NFC", "East"),
    "Philadelphia Eagles": Team("Philadelphia Eagles", 9, 7, 6, "NFC", "East"),
    "Washington Commanders": Team("Washington Commanders", 5, 5, 5, "NFC", "East"),

    #NFC South
    "New Orleans Saints": Team("New Orleans Saints", 6, 6, 6, "NFC", "South"),
    "Atlanta Falcons": Team("Atlanta Falcons", 6, 5, 6, "NFC", "South"),
    "Carolina Panthers": Team("Carolina Panthers", 5, 5, 5, "NFC", "South"),
    "Tampa Bay Buccaneers": Team("Tampa Bay Buccaneers", 6, 6, 5, "NFC", "South"),

    #NFC West
    "Los Angeles Rams": Team("Los Angeles Rams", 7, 6, 5, "NFC", "West"),
    "San Francisco 49ers": Team("San Francisco 49ers", 9, 9, 7, "NFC", "West"),
    "Seattle Seahawks": Team("Seattle Seahawks", 7, 6, 6, "NFC", "West"),
    "Arizona Cardinals": Team("Arizona Cardinals", 5, 5, 5, "NFC", "West"),

    #AFC North
    "Cleveland Browns": Team("Cleveland Browns", 7, 8, 4, "AFC", "North"),
    "Pittsburgh Steelers": Team("Pittsburgh Steelers", 6, 7, 5, "AFC", "North"),
    "Baltimore Ravens": Team("Baltimore Ravens", 8, 8, 6, "AFC", "North"),
    "Cincinnati Bengals": Team("Cincinnati Bengals", 8, 7, 6, "AFC", "North"),

    #AFC East
    "Buffalo Bills": Team("Buffalo Bills", 9, 7, 6, "AFC", "East"),
    "Miami Dolphins": Team("Miami Dolphins", 8, 6, 6, "AFC", "East"),
    "New England Patriots": Team("New England Patriots", 6, 7, 5, "AFC", "East"),
    "New York Jets": Team("New York Jets", 6, 7, 5, "AFC", "East"),

    #AFC South
    "Houston Texans": Team("Houston Texans", 7, 6, 6, "AFC", "South"),
    "Indianapolis Colts": Team("Indianapolis Colts", 6, 6, 5, "AFC", "South"),
    "Jacksonville Jaguars": Team("Jacksonville Jaguars", 7, 6, 6, "AFC", "South"),
    "Tennessee Titans": Team("Tennessee Titans", 6, 6, 5, "AFC", "South"),

    #AFC West
    "Kansas City Chiefs": Team("Kansas City Chiefs", 9, 8, 7, "AFC", "West"),
    "Denver Broncos": Team("Denver Broncos", 6, 6, 5, "AFC", "West"),
    "Las Vegas Raiders": Team("Las Vegas Raiders", 6, 5, 5, "AFC", "West"),
    "Los Angeles Chargers": Team("Los Angeles Chargers", 7, 6, 6, "AFC", "West"),
}
