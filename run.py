"""Run the whole analysis: read the data, clean it, load it, query it and draw the charts."""
from pathlib import Path

from analysis.charts import chasing_chart, scoring_chart, team_chart
from analysis.clean import clean_deliveries, clean_matches, read_names
from analysis.database import build_database, run_query
from analysis.load import read_deliveries, read_match_info

ROOT = Path(__file__).resolve().parent
QUERIES = [
    "champions", "team_records", "toss_by_decision", "toss_by_season", "scoring_by_season",
    "runs_by_phase", "venue_chasing", "top_batters", "top_bowlers",
]


def main():
    data = ROOT / "data"
    zip_path = data / "raw" / "ipl_male_csv2.zip"
    teams = read_names(data / "team_names.csv")
    venues = read_names(data / "venue_names.csv")

    deliveries = clean_deliveries(read_deliveries(zip_path), teams)
    matches = clean_matches(read_match_info(zip_path), deliveries, teams, venues)

    database = ROOT / "ipl.db"
    database.unlink(missing_ok=True)
    connection = build_database(database, matches, deliveries)
    results = {name: run_query(connection, name) for name in QUERIES}
    connection.close()

    (ROOT / "results").mkdir(exist_ok=True)
    for name, table in results.items():
        table.to_csv(ROOT / "results" / f"{name}.csv", index=False, lineterminator="\n")

    charts = ROOT / "docs" / "charts"
    charts.mkdir(parents=True, exist_ok=True)
    scoring_chart(results["scoring_by_season"], charts / "scoring_by_season.png")
    chasing_chart(results["venue_chasing"], charts / "venue_chasing.png")
    team_chart(results["team_records"], charts / "team_records.png")

    print(f"{len(matches)} matches, {len(deliveries)} balls, {matches['venue'].nunique()} grounds")
    print(f"Results saved in {ROOT / 'results'}")


if __name__ == "__main__":
    main()
