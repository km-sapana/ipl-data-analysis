"""Read the Cricsheet zip without unpacking it."""
import csv
import io
import zipfile

import pandas as pd

DELIVERY_COLUMNS = [
    "match_id", "innings", "ball", "batting_team", "bowling_team", "striker", "bowler",
    "runs_off_bat", "extras", "wides", "noballs", "non_boundary", "wicket_type",
    "player_dismissed",
]


def parse_info(lines):
    """Turn one match's info file into one row. Keys such as team and date can repeat."""
    info = {}
    for record in csv.reader(lines):
        if len(record) >= 3 and record[0] == "info":
            info.setdefault(record[1], []).append(record[2:])

    def first(key):
        return info[key][0][0] if key in info else None

    teams = [value[0] for value in info["team"]]
    # target_overs is stored as "innings, overs", for example 2,20
    target_overs = float(info["target_overs"][0][-1]) if "target_overs" in info else None
    return {
        "match_id": int(first("match_id")),
        "season_label": first("season"),
        "match_date": first("date"),
        "venue": first("venue"),
        "city": first("city"),
        "team1": teams[0],
        "team2": teams[1],
        "toss_winner": first("toss_winner"),
        "toss_decision": first("toss_decision"),
        "winner": first("winner"),
        "outcome": first("outcome"),
        "super_over_winner": first("eliminator"),
        "method": first("method"),
        "win_by_runs": first("winner_runs"),
        "win_by_wickets": first("winner_wickets"),
        "match_number": first("match_number"),
        "target_overs": target_overs,
    }


def read_match_info(zip_path):
    rows = []
    with zipfile.ZipFile(zip_path) as archive:
        for name in sorted(archive.namelist()):
            if name.endswith("_info.csv"):
                with archive.open(name) as file:
                    rows.append(parse_info(io.TextIOWrapper(file, encoding="utf-8")))
    return pd.DataFrame(rows)


def read_deliveries(zip_path):
    with zipfile.ZipFile(zip_path) as archive, archive.open("all_matches.csv") as file:
        return pd.read_csv(file, usecols=DELIVERY_COLUMNS, low_memory=False)
