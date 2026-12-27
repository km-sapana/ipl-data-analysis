"""Clean the match and ball-by-ball data."""
import pandas as pd

TEAM_COLUMNS = ["team1", "team2", "toss_winner", "winner", "super_over_winner"]
MATCH_COLUMNS = [
    "match_id", "season", "match_date", "venue", "city", "team1", "team2", "toss_winner",
    "toss_decision", "batting_first", "result", "winner", "win_by_runs", "win_by_wickets",
    "reduced", "is_playoff", "is_final",
]
DELIVERY_COLUMNS = [
    "match_id", "innings", "over_no", "batting_team", "bowling_team", "batter", "bowler",
    "runs_off_bat", "extras", "wides", "noballs", "non_boundary", "wicket_type",
    "player_dismissed",
]


def read_names(path):
    """Read a two-column file of old name -> name to use."""
    table = pd.read_csv(path)
    return dict(zip(table["name_in_data"], table["name_used"], strict=True))


def clean_deliveries(raw, team_names):
    balls = raw[raw["innings"] <= 2].copy()  # innings 3 and above are super overs
    balls["over_no"] = balls["ball"].astype(int) + 1  # ball 0.1 is the first ball of over 1
    for column in ["wides", "noballs", "non_boundary"]:
        balls[column] = balls[column].fillna(0).astype(int)
    for column in ["batting_team", "bowling_team"]:
        balls[column] = balls[column].replace(team_names)
    balls = balls.rename(columns={"striker": "batter"})
    return balls[DELIVERY_COLUMNS]


def clean_matches(info, deliveries, team_names, venue_names):
    matches = info.copy()
    for column in TEAM_COLUMNS:
        matches[column] = matches[column].replace(team_names)
    matches["venue"] = matches["venue"].replace(venue_names)

    dates = pd.to_datetime(matches["match_date"], format="%Y/%m/%d")
    # Labels such as "2007/08" become the year the season was played.
    matches["season"] = dates.dt.year
    matches["match_date"] = dates.dt.strftime("%Y-%m-%d")

    matches["result"] = matches["outcome"].fillna("normal")
    # A tied match is decided by a super over.
    matches["winner"] = matches["winner"].fillna(matches["super_over_winner"])
    for column in ["win_by_runs", "win_by_wickets"]:
        matches[column] = pd.to_numeric(matches[column]).astype("Int64")
    shortened = matches["method"].notna() | (matches["target_overs"] < 20)
    matches["reduced"] = shortened.astype(int)

    matches["is_playoff"] = matches["match_number"].isna().astype(int)
    last_day = dates.groupby(matches["season"]).transform("max")
    matches["is_final"] = (dates == last_day).astype(int)

    first_innings = deliveries[deliveries["innings"] == 1]
    batting_first = first_innings.groupby("match_id")["batting_team"].first()
    matches["batting_first"] = matches["match_id"].map(batting_first)
    return matches[MATCH_COLUMNS].sort_values("match_date", kind="stable")
