from pathlib import Path

import pandas as pd
import pytest

from analysis.clean import clean_deliveries, clean_matches, read_names
from analysis.database import build_database, run_query
from analysis.load import parse_info, read_deliveries, read_match_info

ROOT = Path(__file__).resolve().parent.parent
TEAMS = {"Delhi Daredevils": "Delhi Capitals"}
VENUES = {"Feroz Shah Kotla, Delhi": "Arun Jaitley Stadium, Delhi"}


def info_row(match_id, date, **change):
    row = {
        "match_id": match_id, "season_label": "2025", "match_date": date,
        "venue": "Wankhede Stadium, Mumbai", "city": "Mumbai",
        "team1": "Mumbai Indians", "team2": "Delhi Daredevils",
        "toss_winner": "Mumbai Indians", "toss_decision": "field",
        "winner": "Mumbai Indians", "outcome": None, "super_over_winner": None, "method": None,
        "win_by_runs": None, "win_by_wickets": "5", "match_number": "1", "target_overs": 20.0,
    }
    return row | change


def ball(match_id, innings=1, number=0.1, **change):
    batting = "Delhi Daredevils" if innings == 1 else "Mumbai Indians"
    bowling = "Mumbai Indians" if innings == 1 else "Delhi Daredevils"
    row = {
        "match_id": match_id, "innings": innings, "ball": number,
        "batting_team": batting, "bowling_team": bowling, "striker": "A Batter",
        "bowler": "B Bowler", "runs_off_bat": 1, "extras": 0, "wides": None, "noballs": None,
        "non_boundary": None, "wicket_type": None, "player_dismissed": None,
    }
    return row | change


def prepare(info_rows, balls):
    deliveries = clean_deliveries(pd.DataFrame(balls), TEAMS)
    matches = clean_matches(pd.DataFrame(info_rows), deliveries, TEAMS, VENUES)
    return matches, deliveries


def query(name, info_rows, balls):
    return run_query(build_database(":memory:", *prepare(info_rows, balls)), name)


def test_info_file_is_read_into_one_row():
    lines = [
        "version,2.4.0", "info,team,Mumbai Indians", "info,team,Delhi Daredevils",
        "info,season,2007/08", "info,date,2008/04/20", "info,match_id,7",
        "info,target_overs,2,20", "info,player,Mumbai Indians,A Player",
    ]
    row = parse_info(lines)
    assert row["match_id"] == 7 and row["team2"] == "Delhi Daredevils"
    assert row["season_label"] == "2007/08" and row["target_overs"] == 20
    assert row["winner"] is None


def test_old_team_and_venue_names_are_replaced():
    matches, deliveries = prepare(
        [info_row(1, "2025/04/01", venue="Feroz Shah Kotla, Delhi")], [ball(1)])
    assert matches.iloc[0]["team2"] == "Delhi Capitals"
    assert matches.iloc[0]["venue"] == "Arun Jaitley Stadium, Delhi"
    assert deliveries.iloc[0]["batting_team"] == "Delhi Capitals"


def test_season_is_the_year_it_was_played():
    matches, _ = prepare([info_row(1, "2008/04/20", season_label="2007/08")], [ball(1)])
    assert matches.iloc[0]["season"] == 2008


def test_tie_winner_comes_from_the_super_over():
    tied = info_row(1, "2025/04/01", winner=None, outcome="tie",
                    super_over_winner="Delhi Daredevils")
    matches, _ = prepare([tied], [ball(1)])
    assert matches.iloc[0]["result"] == "tie"
    assert matches.iloc[0]["winner"] == "Delhi Capitals"


def test_final_is_the_last_match_of_the_season():
    rows = [info_row(1, "2025/04/01"), info_row(2, "2025/05/30", match_number=None)]
    matches, _ = prepare(rows, [ball(1), ball(2)])
    assert list(matches["is_final"]) == [0, 1]
    assert list(matches["is_playoff"]) == [0, 1]


def test_rain_shortened_match_is_marked():
    matches, _ = prepare([info_row(1, "2025/04/01", target_overs=12.0)], [ball(1)])
    assert matches.iloc[0]["reduced"] == 1


def test_super_over_balls_are_left_out_and_overs_numbered_from_one():
    _, deliveries = prepare([info_row(1, "2025/04/01")],
                            [ball(1, number=0.1), ball(1, number=19.6), ball(1, innings=3)])
    assert list(deliveries["over_no"]) == [1, 20]


def test_batting_first_comes_from_the_first_innings():
    matches, _ = prepare([info_row(1, "2025/04/01")], [ball(1, innings=1), ball(1, innings=2)])
    assert matches.iloc[0]["batting_first"] == "Delhi Capitals"


def test_wides_are_not_balls_faced():
    balls = [ball(1, runs_off_bat=4), ball(1, runs_off_bat=0, extras=1, wides=1),
             ball(1, runs_off_bat=4, non_boundary=1)]
    batter = query("top_batters", [info_row(1, "2025/04/01")], balls).iloc[0]
    assert batter["runs"] == 8 and batter["balls"] == 2 and batter["fours"] == 1


def test_run_outs_and_byes_do_not_count_against_the_bowler():
    balls = [ball(1, wicket_type="caught"), ball(1, wicket_type="run out"),
             ball(1, runs_off_bat=0, extras=4), ball(1, runs_off_bat=0, extras=1, wides=1)]
    bowler = query("top_bowlers", [info_row(1, "2025/04/01")], balls).iloc[0]
    assert bowler["wickets"] == 1 and bowler["balls"] == 3 and bowler["runs_conceded"] == 3


def test_no_result_does_not_count_in_win_percentage():
    rows = [info_row(1, "2025/04/01"), info_row(2, "2025/04/01", winner=None, outcome="no result")]
    rows += [info_row(number, "2025/04/02") for number in range(3, 51)]
    teams = query("team_records", rows, [ball(number) for number in range(1, 51)])
    mumbai = teams.set_index("team").loc["Mumbai Indians"]
    assert mumbai["played"] == 50 and mumbai["no_result"] == 1 and mumbai["win_pct"] == 100


def test_first_innings_total_includes_extras():
    balls = [ball(1, runs_off_bat=6), ball(1, runs_off_bat=0, extras=2), ball(1, innings=2)]
    season = query("scoring_by_season", [info_row(1, "2025/04/01")], balls).iloc[0]
    assert season["avg_first_innings"] == 8


@pytest.fixture(scope="module")
def real_data():
    zip_path = ROOT / "data" / "raw" / "ipl_male_csv2.zip"
    teams = read_names(ROOT / "data" / "team_names.csv")
    venues = read_names(ROOT / "data" / "venue_names.csv")
    deliveries = clean_deliveries(read_deliveries(zip_path), teams)
    matches = clean_matches(read_match_info(zip_path), deliveries, teams, venues)
    return build_database(":memory:", matches, deliveries)


def test_champions_match_the_real_winners(real_data):
    expected = {
        2008: "Rajasthan Royals", 2009: "Deccan Chargers", 2010: "Chennai Super Kings",
        2011: "Chennai Super Kings", 2012: "Kolkata Knight Riders", 2013: "Mumbai Indians",
        2014: "Kolkata Knight Riders", 2015: "Mumbai Indians", 2016: "Sunrisers Hyderabad",
        2017: "Mumbai Indians", 2018: "Chennai Super Kings", 2019: "Mumbai Indians",
        2020: "Mumbai Indians", 2021: "Chennai Super Kings", 2022: "Gujarat Titans",
        2023: "Chennai Super Kings", 2024: "Kolkata Knight Riders",
        2025: "Royal Challengers Bengaluru",
    }
    champions = run_query(real_data, "champions").set_index("season")["champion"]
    assert champions.loc[2008:2025].to_dict() == expected


def test_every_ball_belongs_to_a_known_match(real_data):
    orphans = real_data.execute(
        "SELECT COUNT(*) FROM deliveries WHERE match_id NOT IN (SELECT match_id FROM matches)"
    ).fetchone()[0]
    assert orphans == 0


def test_old_names_are_gone_from_the_real_data(real_data):
    sql = ("SELECT team1 FROM matches UNION SELECT team2 FROM matches "
           "UNION SELECT venue FROM matches")
    names = {row[0] for row in real_data.execute(sql)}
    old = set(read_names(ROOT / "data" / "team_names.csv"))
    old |= set(read_names(ROOT / "data" / "venue_names.csv"))
    assert not names & old
