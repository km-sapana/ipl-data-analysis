-- Grounds with at least 25 complete matches: average first-innings total,
-- and how often the team batting second won.
WITH first_innings AS (
    SELECT match_id, SUM(runs_off_bat + extras) AS total
    FROM deliveries
    WHERE innings = 1
    GROUP BY match_id
)
SELECT m.venue,
       COUNT(*)                                                       AS matches,
       ROUND(AVG(f.total), 1)                                         AS avg_first_innings,
       ROUND(100.0 * SUM(m.winner <> m.batting_first) / COUNT(*), 1)  AS chasing_won_pct
FROM matches m
JOIN first_innings f ON f.match_id = m.match_id
WHERE m.result = 'normal' AND m.reduced = 0
GROUP BY m.venue
HAVING COUNT(*) >= 25
ORDER BY chasing_won_pct DESC;
