import tkinter as tk
from tkinter import messagebox
from teams import all_teams
from utils import gen_score, load_summary, load_playoff_summary, play_audio_clip, show_image, play_video_clip
from playoffs import get_playoff_seeds
from background_sim import simulate_background_games
from excel_logger import log_background_results_to_excel
from openpyxl import Workbook
import json
import os
import random

class NFLDreamSimulatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("NFL Dream Simulator")
        self.root.geometry("900x600")
        self.root.configure(bg="#f0f4f7")

        self.reset_all_teams()
        self.bears = all_teams["Chicago Bears"]
        self.schedule = [
            "Detroit Lions", "Green Bay Packers", "Minnesota Vikings", "Dallas Cowboys",
            "New York Giants", "Cleveland Browns", "Pittsburgh Steelers", "New Orleans Saints",
            "Detroit Lions", "Green Bay Packers", "Minnesota Vikings", "Philadelphia Eagles",
            "Washington Commanders", "Baltimore Ravens", "Cincinnati Bengals", "San Francisco 49ers",
            "Las Vegas Raiders"
        ]
        self.week_index = 0
        self.playoffs_started = False
        self.playoff_log = []
        self.pep_talk = tk.BooleanVar()

        with open("ai_outputs/scenario_map.json") as f:
            self.scenario_map = json.load(f)

        self.filename = "season_results.xlsx"
        if os.path.exists(self.filename):
            os.remove(self.filename)
        self.wb = Workbook()
        self.sheet = self.wb.active
        self.sheet.title = "Bears_Season"
        self.sheet.append(["Week", "Opponent", "Location", "Bears Score", "Opponent Score", "Result", "Record"])
        self.playoff_sheet = self.wb.create_sheet("Playoffs")
        self.playoff_sheet.append(["Round", "Matchup", "Score", "Winner"])

        self.show_title_screen()

    def reset_all_teams(self):
        for team in all_teams.values():
            team.wins = 0
            team.losses = 0
            team.games_played = 0

    def show_title_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        tk.Label(self.root, text="NFL Dream Simulator", font=("Segoe UI", 24, "bold"), bg="#f0f4f7").pack(pady=30)
        tk.Label(self.root, text="Created by Rohan Mehta", font=("Segoe UI", 14), bg="#f0f4f7").pack(pady=10)
        tk.Button(self.root, text="Start", font=("Segoe UI", 14), bg="#007acc", fg="white", command=self.show_directions).pack(pady=30)

    def show_directions(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        directions = (
            "Welcome to the NFL Dream Simulator!\n\n"
            "You will guide the Chicago Bears through a full 17-week NFL season.\n"
            "Each week, choose whether to give a pep talk to boost morale.\n"
            "Every 3 weeks, select a training focus to improve offense or defense.\n"
            "Game summaries will be shown after each match.\n"
            "If you qualify for the playoffs, your journey to the Super Bowl continues!"
        )
        tk.Label(self.root, text="How to Play", font=("Segoe UI", 20, "bold"), bg="#f0f4f7").pack(pady=10)
        tk.Label(self.root, text=directions, font=("Segoe UI", 12), bg="#f0f4f7", justify="left", wraplength=700).pack(pady=20)
        tk.Button(self.root, text="Begin Season", font=("Segoe UI", 14), bg="#28a745", fg="white", command=self.show_game_screen).pack(pady=30)

    def show_game_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        self.summary_text = tk.Text(self.root, height=15, width=100, wrap=tk.WORD, font=("Segoe UI", 11))
        self.summary_text.pack(pady=10)
        self.info_label = tk.Label(self.root, text="", font=("Segoe UI", 14), bg="#f0f4f7")
        self.info_label.pack(pady=5)
        self.record_label = tk.Label(self.root, text="Record: 0-0", font=("Segoe UI", 12), bg="#f0f4f7")
        self.record_label.pack()
        self.playoff_status_label = tk.Label(self.root, text="", font=("Segoe UI", 12), bg="#f0f4f7")
        self.playoff_status_label.pack()
        tk.Checkbutton(self.root, text="Give Pep Talk?", variable=self.pep_talk, font=("Segoe UI", 12), bg="#f0f4f7").pack(pady=5)
        tk.Button(self.root, text="Simulate Week", font=("Segoe UI", 14), bg="#007acc", fg="white", command=self.simulate_week).pack(pady=10)

    def simulate_week(self):
        if self.week_index >= len(self.schedule):
            return

        opponent_name = self.schedule[self.week_index]
        opponent = all_teams[opponent_name]

        self.bears.games_played += 1
        opponent.games_played += 1

        original = (self.bears.offense, self.bears.defense, self.bears.luck)

        if self.pep_talk.get():
            self.bears.offense += 1
            self.bears.defense += 1
            self.bears.luck += random.choice([0, 1, 2])

        b_score = gen_score(self.bears, opponent)
        o_score = gen_score(opponent, self.bears)

        self.bears.offense, self.bears.defense, self.bears.luck = original

        while b_score == o_score:
            b_score += random.choice([3, 7])
            o_score += random.choice([3, 7])

        result = "win" if b_score > o_score else "loss"
        if result == "win":
            self.bears.wins += 1
            opponent.losses += 1
        else:
            self.bears.losses += 1
            opponent.wins += 1

        week = self.week_index + 1
        self.info_label.config(text=f"Week {week}: Bears {b_score} - {o_score} {opponent.name} ({result.upper()})")
        self.record_label.config(text=f"Record: {self.bears.wins}-{self.bears.losses}")

        summary = load_summary(week, result)
        self.summary_text.delete(1.0, tk.END)
        self.summary_text.insert(tk.END, summary)

        location = "Home" if week <= 8 else "Away"
        record = f"{self.bears.wins}-{self.bears.losses}"
        self.sheet.append([week, opponent.name, location, b_score, o_score, result.upper(), record])

        bg_results = simulate_background_games(all_teams, exclude_teams=["Chicago Bears", opponent_name])
        log_background_results_to_excel(bg_results, week, self.wb)

        if week % 3 == 0:
            self.offer_upgrade()

        self.week_index += 1
        self.wb.save(self.filename)

        if self.week_index == len(self.schedule):
            self.append_final_standings()
            self.playoffs_started = True
            if self.bears.wins >= 9:
                messagebox.showinfo("Playoffs", "The Bears made the playoffs!")
                self.simulate_gui_playoffs()
            else:
                self.info_label.config(text="Bears missed the playoffs.")
                path = self.scenario_map["season_outcome"].get("missed_playoffs")
                if path:
                    self.root.after(2000, lambda: play_video_clip(path))
                    self.root.after(6000, self.show_final_recap)

    def append_final_standings(self):
        standings_sheet = self.wb.create_sheet("Final_Standings")
        standings_sheet.append(["Conference", "Division", "Team", "Wins", "Losses", "Games Played"])
        sorted_teams = sorted(all_teams.values(), key=lambda t: (t.conference, t.division, -t.wins, t.losses))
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
        self.wb.save(self.filename)

    def offer_upgrade(self):
        upgrade_window = tk.Toplevel(self.root)
        upgrade_window.title("Choose Training Focus")
        upgrade_window.geometry("300x150")

        def apply_upgrade(choice):
            if choice == "offense":
                self.bears.offense += 1
            else:
                self.bears.defense += 1
            upgrade_window.destroy()

        tk.Label(upgrade_window, text="Select an upgrade:", font=("Segoe UI", 12)).pack(pady=10)
        tk.Button(upgrade_window, text="Offense", command=lambda: apply_upgrade("offense"), width=15).pack(pady=5)
        tk.Button(upgrade_window, text="Defense", command=lambda: apply_upgrade("defense"), width=15).pack(pady=5)

    def record_playoff_result(self, round_name, team1, team2, score1, score2, winner):
        matchup = f"{team1.name} vs {team2.name}"
        score = f"{score1}-{score2}"
        self.playoff_sheet.append([round_name, matchup, score, winner.name])
        self.wb.save(self.filename)

    def show_transition(self, round_name):
        popup = tk.Toplevel(self.root)
        popup.title(f"{round_name} Round")
        popup.grab_set()
        tk.Label(popup, text=f"{round_name} Round Begins!", font=("Segoe UI", 16)).pack(padx=20, pady=20)
        tk.Button(popup, text="Continue", command=popup.destroy, font=("Segoe UI", 12)).pack(pady=10)
        self.playoff_status_label.config(text=f"Next up: {round_name} Round")
        return popup

    def simulate_gui_playoffs(self):
        self.info_label.config(text="Playoffs Begin!")
        self.summary_text.delete(1.0, tk.END)

        def gui_play_game(team1, team2, round_name):
            popup = self.show_transition(round_name)
            self.root.wait_window(popup)

            b_score = gen_score(team1, team2)
            o_score = gen_score(team2, team1)
            while b_score == o_score:
                b_score += 3

            winner = team1 if b_score > o_score else team2
            outcome = "win" if winner.name == "Chicago Bears" else "loss"

            self.info_label.config(text=f"{round_name}: {team1.name} vs. {team2.name}\nFinal: {b_score}-{o_score} | {outcome.upper()}")
            summary = load_playoff_summary(round_name.lower(), outcome)
            self.summary_text.delete(1.0, tk.END)
            self.summary_text.insert(tk.END, summary)

            self.record_playoff_result(round_name, team1, team2, b_score, o_score, winner)

            audio = self.scenario_map.get("playoff_audio", {}).get(round_name.lower(), {}).get(outcome)
            image = self.scenario_map.get("playoff_images", {}).get(round_name.lower(), {}).get(outcome)

            if audio:
                self.root.after(1000, lambda: play_audio_clip(audio))
            if image:
                self.root.after(2000, lambda: show_image(image))

            return winner if outcome == "win" else None

        seeds = get_playoff_seeds(all_teams, "NFC")
        wc_games = [(2, 7), (3, 6), (4, 5)]
        wc_winners = []
        for s1, s2 in wc_games:
            winner = gui_play_game(seeds[s1], seeds[s2], "Wildcard")
            if not winner:
                play_video_clip(self.scenario_map["season_outcome"].get("lost_in_playoffs"))
                self.root.after(3000, self.show_final_recap)
                return
            wc_winners.append(winner)

        seed_1 = seeds[1]
        wc_sorted = sorted(wc_winners, key=lambda t: (t.wins, -t.losses))
        lowest = wc_sorted[0]
        others = wc_sorted[1:]
        div1 = gui_play_game(seed_1, lowest, "Divisional")
        if not div1:
            play_video_clip(self.scenario_map["season_outcome"].get("lost_in_playoffs"))
            self.root.after(3000, self.show_final_recap)
            return
        div2 = gui_play_game(others[0], others[1], "Divisional")
        if not div2:
            play_video_clip(self.scenario_map["season_outcome"].get("lost_in_playoffs"))
            self.root.after(3000, self.show_final_recap)
            return

        conf = gui_play_game(div1, div2, "Conference")
        if not conf:
            play_video_clip(self.scenario_map["season_outcome"].get("lost_in_playoffs"))
            self.root.after(3000, self.show_final_recap)
            return

        afc_champ = get_playoff_seeds(all_teams, "AFC")[1]
        sb = gui_play_game(conf, afc_champ, "Superbowl")
        if not sb:
            play_video_clip(self.scenario_map["season_outcome"].get("lost_in_playoffs"))
            self.root.after(3000, self.show_final_recap)
            return

        if sb.name == "Chicago Bears":
            messagebox.showinfo("Champions!", "Bears are Super Bowl Champions!")
            self.info_label.config(text="\U0001F3C6 Champions!")
            path = self.scenario_map["season_outcome"].get("won_superbowl")
            if path:
                self.root.after(3000, lambda: play_video_clip(path))

        self.root.after(6000, self.show_final_recap)

    def show_final_recap(self):
        recap_window = tk.Toplevel(self.root)
        recap_window.title("Season Summary")
        recap_text = f"Final Bears Record: {self.bears.wins}-{self.bears.losses}\n\nThank you for playing the NFL Dream Simulator!"
        tk.Label(recap_window, text=recap_text, font=("Segoe UI", 14), wraplength=400, justify="left").pack(padx=20, pady=20)

        def restart():
            self.root.destroy()
            import main
            main.main()

        tk.Button(recap_window, text="Play Again", command=restart, font=("Segoe UI", 12)).pack(pady=5)
        tk.Button(recap_window, text="Exit", command=self.root.quit, font=("Segoe UI", 12)).pack(pady=5)
