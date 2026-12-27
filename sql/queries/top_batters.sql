-- Top 10 run scorers. Wides don't count as balls faced.
SELECT batter,
       SUM(runs_off_bat)                                     AS runs,
       SUM(wides = 0)                                        AS balls,
       ROUND(100.0 * SUM(runs_off_bat) / SUM(wides = 0), 1)  AS strike_rate,
       SUM(runs_off_bat = 4 AND non_boundary = 0)            AS fours,
       SUM(runs_off_bat = 6 AND non_boundary = 0)            AS sixes
FROM deliveries
GROUP BY batter
ORDER BY runs DESC
LIMIT 10;
