SELECT campaign,sum(spend) spend,sum(conversions) conversions,
CASE WHEN sum(clicks)<500 THEN 'Measure' WHEN sum(conversions)<.02*sum(clicks) THEN 'Investigate' ELSE 'Monitor' END action FROM facts GROUP BY campaign HAVING sum(spend)>=1000 ORDER BY spend DESC;
