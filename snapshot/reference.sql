WITH ranked AS (
  SELECT *, ROW_NUMBER() OVER (
    PARTITION BY team, invoice ORDER BY ts DESC, seq DESC
  ) AS rn
  FROM events WHERE ts <= :cutoff
)
SELECT team, COUNT(*), SUM(cents) FROM ranked
WHERE rn = 1 AND state = 'pending'
GROUP BY team ORDER BY team;
