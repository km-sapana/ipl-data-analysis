-- Runs per over in each phase of an innings, season by season.
-- Powerplay is overs 1-6, middle overs 7-15, death overs 16-20.
WITH balls AS (
    SELECT m.season,
           CASE WHEN d.over_no <= 6 THEN 'powerplay'
                WHEN d.over_no <= 15 THEN 'middle'
                ELSE 'death' END                 AS phase,
           d.runs_off_bat + d.extras             AS runs,
           (d.wides = 0 AND d.noballs = 0)       AS legal_ball
    FROM deliveries d
    JOIN matches m ON m.match_id = d.match_id
    WHERE m.reduced = 0 AND m.result <> 'no result'
)
SELECT season,
       ROUND(6.0 * SUM(CASE WHEN phase = 'powerplay' THEN runs END)
             / SUM(CASE WHEN phase = 'powerplay' THEN legal_ball END), 2) AS powerplay,
       ROUND(6.0 * SUM(CASE WHEN phase = 'middle' THEN runs END)
             / SUM(CASE WHEN phase = 'middle' THEN legal_ball END), 2)    AS middle,
       ROUND(6.0 * SUM(CASE WHEN phase = 'death' THEN runs END)
             / SUM(CASE WHEN phase = 'death' THEN legal_ball END), 2)     AS death
FROM balls
GROUP BY season
ORDER BY season;
