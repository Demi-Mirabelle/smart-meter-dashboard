-- 1. Daily total kWh across all meters
SELECT DATE(timestamp) AS day, ROUND(SUM(kwh), 1) AS total_kwh
FROM readings
GROUP BY day
ORDER BY day;

-- 2. Top 5 peak hours of the day (average kWh per reading)
SELECT CAST(strftime('%H', timestamp) AS INTEGER) AS hour, ROUND(AVG(kwh), 3) AS avg_kwh
FROM readings
GROUP BY hour
ORDER BY avg_kwh DESC
LIMIT 5;

-- 3. Top 10 consumers
SELECT m.meter_id, m.neighbourhood, m.type, ROUND(SUM(r.kwh), 1) AS total_kwh
FROM readings r
JOIN meters m ON m.meter_id = r.meter_id
GROUP BY m.meter_id
ORDER BY total_kwh DESC
LIMIT 10;

-- 4. Average usage per neighbourhood
SELECT m.neighbourhood, ROUND(AVG(r.kwh), 3) AS avg_kwh
FROM readings r
JOIN meters m ON m.meter_id = r.meter_id
GROUP BY m.neighbourhood
ORDER BY avg_kwh DESC;