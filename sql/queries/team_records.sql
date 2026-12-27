-- Each team's all-time record (teams with at least 50 matches).
-- Matches with no result don't count towards the win percentage.
WITH appearances AS (
    SELECT team1 AS team, winner, result, is_final FROM matches
    UNION ALL
    SELECT team2, winner, result, is_final FROM matches
)
SELECT team,
       COUNT(*)                                                      AS played,
       SUM(winner = team)                                            AS won,
       SUM(result = 'no result')                                     AS no_result,
       ROUND(100.0 * SUM(winner = team) / SUM(result <> 'no result'), 1) AS win_pct,
       SUM(is_final = 1 AND winner = team)                           AS titles
FROM appearances
GROUP BY team
HAVING COUNT(*) >= 50
ORDER BY win_pct DESC;
