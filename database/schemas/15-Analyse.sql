ANALYSE;

EXPLAIN ANALYZE
SELECT *
FROM recensements
WHERE exploitation_id = 1;

EXPLAIN ANALYZE
SELECT *
FROM recensements
ORDER BY date_recensement DESC
LIMIT 50;