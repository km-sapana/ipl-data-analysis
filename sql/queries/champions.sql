-- The winner of each season's final.
SELECT season, winner AS champion, venue
FROM matches
WHERE is_final = 1
ORDER BY season;
