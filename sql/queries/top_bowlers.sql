-- Top 10 wicket takers. Run outs don't count to the bowler,
-- and byes and leg byes aren't counted against them.
SELECT bowler,
       SUM(wicket_type IN ('bowled', 'caught', 'lbw', 'stumped',
                           'caught and bowled', 'hit wicket'))          AS wickets,
       SUM(wides = 0 AND noballs = 0)                                   AS balls,
       SUM(runs_off_bat + wides + noballs)                              AS runs_conceded,
       ROUND(6.0 * SUM(runs_off_bat + wides + noballs)
             / SUM(wides = 0 AND noballs = 0), 2)                       AS economy
FROM deliveries
GROUP BY bowler
ORDER BY wickets DESC, economy
LIMIT 10;
