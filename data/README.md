# Data

`raw/ipl_male_csv2.zip` is the men's IPL ball-by-ball data from [Cricsheet](https://cricsheet.org/downloads/),
downloaded on 27 December 2026. It covers 1,243 matches from 2008 to 2026.

Cricsheet's data is under the [Open Data Commons Attribution License](https://opendatacommons.org/licenses/by/1-0/).
Credit: data from Cricsheet, https://cricsheet.org.

To get the latest version, run `python -m analysis.download`. New matches will change the results.

`team_names.csv` and `venue_names.csv` list the old or alternative names in the data and the one name
used in this project for each team and ground.
