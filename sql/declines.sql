WITH monthly AS (SELECT campaign,month,1.0*sum(conversions)/nullif(sum(clicks),0) cvr FROM facts GROUP BY campaign,month),
changes AS (SELECT *,lag(cvr) OVER(PARTITION BY campaign ORDER BY month) previous FROM monthly)
SELECT *,cvr-previous delta FROM changes WHERE cvr<previous ORDER BY delta;
