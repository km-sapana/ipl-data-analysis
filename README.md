# IPL Data Analysis

[![CI](https://github.com/km-sapana/ipl-data-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/km-sapana/ipl-data-analysis/actions/workflows/ci.yml)

Every men's IPL match from 2008 to 2026 (1,243 matches, about 295,000 balls), cleaned with Python,
loaded into SQLite and analysed with SQL.

![Average first-innings score by season](docs/charts/scoring_by_season.png)

## What the data shows

| Question | Answer | SQL |
|---|---|---|
| Are teams scoring more? | Yes. The average first-innings score rose from 163 in 2008 to 196 in 2026, and most of the rise came from 2023 onwards | [scoring_by_season](sql/queries/scoring_by_season.sql) |
| Where in the innings? | Powerplay scoring rose from 7.7 runs an over in 2008 to 10.1 in 2026 | [runs_by_phase](sql/queries/runs_by_phase.sql) |
| Does winning the toss help? | Only a little: toss winners won 51.4% of matches. Teams that chose to field won 54.4%, teams that chose to bat 45.4% | [toss_by_decision](sql/queries/toss_by_decision.sql) |
| Do captains prefer to chase? | Yes, in recent seasons: 82% of toss winners fielded first in 2026, against 35% in 2010. It hasn't risen every year (55% in 2020) | [toss_by_season](sql/queries/toss_by_season.sql) |
| Where is chasing easiest? | Jaipur, where the team batting second won 66% of the time. Four of the 16 grounds with 25 or more matches are under 50%: Pune, Chennai, Brabourne and Ahmedabad | [venue_chasing](sql/queries/venue_chasing.sql) |
| Which team wins most often? | Gujarat Titans (61% from 77 matches). Chennai Super Kings and Mumbai Indians have 5 titles each | [team_records](sql/queries/team_records.sql), [champions](sql/queries/champions.sql) |
| Top run scorer and wicket taker? | Virat Kohli (9,336 runs) and Yuzvendra Chahal (233 wickets) | [top_batters](sql/queries/top_batters.sql), [top_bowlers](sql/queries/top_bowlers.sql) |

The rise in scoring starts in 2023, the first season of the Impact Player rule. This data shows the
two happened together but can't prove that the rule caused it.

Full results are in [`results/`](results). Player totals leave out super overs, so they can differ
slightly from official figures.

![How often the team batting second won, by ground](docs/charts/venue_chasing.png)
![All-time win percentage](docs/charts/team_records.png)

## Cleaning the data

| Problem in the raw data | What I did |
|---|---|
| Teams renamed over the years (Delhi Daredevils, Kings XI Punjab, Royal Challengers Bangalore) | Mapped old names to current ones in [`team_names.csv`](data/team_names.csv) |
| 41 venue names for 36 grounds (for example Feroz Shah Kotla and Arun Jaitley Stadium) | Mapped them to one name each in [`venue_names.csv`](data/venue_names.csv) |
| Season labels such as "2007/08" and "2020/21" | Used the year the matches were played |
| Tied matches have no winner field | Took the winner from the super over |
| Super overs stored as innings 3 to 6 | Left out of the ball-by-ball analysis |
| Matches shortened by rain | Marked, and left out of scoring averages |
| Playoff matches and finals not labelled | Found from the missing match number and the last match of each season |

## How it works

1. [`load.py`](analysis/load.py) reads the Cricsheet zip without unpacking it.
2. [`clean.py`](analysis/clean.py) applies the cleaning rules above (pandas).
3. [`schema.sql`](sql/schema.sql) creates the `matches` and `deliveries` tables, with checks that refuse bad rows.
4. The queries in [`sql/queries`](sql/queries) answer the questions using joins, CTEs, `CASE` and `UNION`.
5. [`charts.py`](analysis/charts.py) draws the charts with Matplotlib.

**Tech:** Python, pandas, SQL (SQLite), Matplotlib, pytest, GitHub Actions

## Run it

Needs Python 3.12 or newer.

```bash
git clone https://github.com/km-sapana/ipl-data-analysis.git
cd ipl-data-analysis
python -m venv .venv
.venv\Scripts\activate          # Mac or Linux: source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

## Test it

```bash
pip install -r requirements-dev.txt
pytest
```

The 15 tests check the cleaning rules, how runs, balls and wickets are counted, and that the
champions found in the data match the real IPL winners from 2008 to 2025. GitHub Actions runs
them on every push.

## Data and license

Match data from [Cricsheet](https://cricsheet.org), under the
[Open Data Commons Attribution License](https://opendatacommons.org/licenses/by/1-0/). See
[`data/README.md`](data/README.md). The code is under the [MIT License](LICENSE).
