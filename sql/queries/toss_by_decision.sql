-- How often the team that won the toss went on to win the match.
SELECT toss_decision                                       AS decision,
       COUNT(*)                                            AS matches,
       ROUND(100.0 * SUM(winner = toss_winner) / COUNT(*), 1) AS toss_winner_won_pct
FROM matches
WHERE result <> 'no result'
GROUP BY toss_decision
UNION ALL
SELECT 'either',
       COUNT(*),
       ROUND(100.0 * SUM(winner = toss_winner) / COUNT(*), 1)
FROM matches
WHERE result <> 'no result';
