-- Average and highest first-innings total per season.
-- Matches shortened by rain, and matches with no result, are left out.
WITH first_innings AS (
    SELECT match_id, SUM(runs_off_bat + extras) AS total
    FROM deliveries
    WHERE innings = 1
    GROUP BY match_id
)
SELECT m.season,
       COUNT(*)              AS matches,
       ROUND(AVG(f.total), 1) AS avg_first_innings,
       MAX(f.total)          AS highest
FROM first_innings f
JOIN matches m ON m.match_id = f.match_id
WHERE m.reduced = 0 AND m.result <> 'no result'
GROUP BY m.season
ORDER BY m.season;
