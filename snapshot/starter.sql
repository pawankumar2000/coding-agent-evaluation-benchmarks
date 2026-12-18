SELECT team, COUNT(*), SUM(cents)
FROM events
WHERE ts <= :cutoff AND state = 'pending'
GROUP BY team ORDER BY team;
