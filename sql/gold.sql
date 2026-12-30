-- Granularidad del producto: día UTC y ruta. Agregar cada hecho antes de unir.
CREATE VIEW daily_route_metrics AS
WITH p AS (
 SELECT substr(paid_at,1,10) day, route_id, count(*) payments, sum(amount_clp) revenue_clp
 FROM fare_payments GROUP BY 1,2
), o AS (
 SELECT substr(observed_at,1,10) day, route_id, count(*) observations, avg(occupancy) avg_occupancy
 FROM observations GROUP BY 1,2
), b AS (
 SELECT substr(event_time,1,10) day, route_id, count(*) accepted_boardings
 FROM boardings GROUP BY 1,2
), keys AS (
 SELECT day,route_id FROM p UNION SELECT day,route_id FROM o UNION SELECT day,route_id FROM b
)
SELECT k.day, k.route_id, r.route_name,
 coalesce(p.payments,0) payments, coalesce(p.revenue_clp,0) revenue_clp,
 coalesce(o.observations,0) observations, o.avg_occupancy,
 coalesce(b.accepted_boardings,0) accepted_boardings
FROM keys k
LEFT JOIN routes r ON k.route_id=r.route_id
LEFT JOIN p ON k.day=p.day AND k.route_id=p.route_id
LEFT JOIN o ON k.day=o.day AND k.route_id=o.route_id
LEFT JOIN b ON k.day=b.day AND k.route_id=b.route_id;
