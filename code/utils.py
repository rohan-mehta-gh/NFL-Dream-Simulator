import random
import json
import subprocess
import os
import platform
from PIL import Image


def gen_score(team, opponent):
    drive_count = 5 + team.offense // 2 - opponent.defense // 3
    drive_count = max(3, drive_count)
    score = 0
    for _ in range(drive_count):
        chance = random.random()
        if chance < 0.3 + team.offense * 0.02:
            score += 7
        elif chance < 0.5 + team.luck * 0.01:
            score += 3
        elif chance < 0.6:
            score += 2
    return score


def load_summary(week, result):
    try:
        with open("ai_outputs/scenario_map.json") as f:
            mapping = json.load(f)
        week_key = f"week{week}"
        path = mapping.get(week_key, {}).get(result)
        if path:
            full_path = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), path)
            with open(full_path, "r") as summary_file:
                return summary_file.read()
        else:
            return f"(No path found in scenario_map.json for week {week} - {result})"
    except Exception as e:
        return f"(Error loading summary for week {week} - {result}: {e})"


def load_playoff_summary(round_name, result):
    try:
        with open("ai_outputs/scenario_map.json") as f:
            mapping = json.load(f)
        path = mapping["playoffs"][round_name][result]
        full_path = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), path)
        with open(full_path, "r") as file:
            return file.read()
    except Exception as e:
        return f"(Error loading playoff summary for {round_name} - {result}: {e})"


def play_audio_clip(path):
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    full_path = os.path.join(base_dir, path)

    if not os.path.exists(full_path):
        print(f"Audio file not found: {full_path}")
        return

    try:
        print(f"Playing audio: {full_path}")
        if platform.system() == "Windows":
            subprocess.Popen(['start', '', full_path], shell=True)
        elif platform.system() == "Darwin":
            os.system(f"afplay '{full_path}'")
        else:
            os.system(f"aplay '{full_path}'")
    except Exception as e:
        print(f"(Audio playback failed: {e})")


def play_video_clip(path):
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    full_path = os.path.join(base_dir, path)

    if not os.path.exists(full_path):
        print(f"Video file not found: {full_path}")
        return

    try:
        print(f"Playing video: {full_path}")
        if platform.system() == "Windows":
            os.startfile(full_path)
        elif platform.system() == "Darwin":
            subprocess.run(["open", full_path])
        else:
            subprocess.run(["xdg-open", full_path])
    except Exception as e:
        print(f"(Video playback failed: {e})")


def show_image(path):
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    full_path = os.path.join(base_dir, path)

    if not os.path.exists(full_path):
        print(f"Image file not found: {full_path}")
        return

    try:
        print(f"Displaying image: {full_path}")
        img = Image.open(full_path)
        img.show()
    except Exception as e:
        print(f"(Image display failed: {e})")
