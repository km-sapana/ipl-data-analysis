-- How often toss winners chose to field first, season by season.
SELECT season,
       COUNT(*)                                               AS matches,
       ROUND(100.0 * SUM(toss_decision = 'field') / COUNT(*), 1) AS chose_field_pct
FROM matches
GROUP BY season
ORDER BY season;
