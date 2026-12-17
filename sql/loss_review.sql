SELECT campaign,sum(spend)-:margin*sum(revenue) shortfall FROM facts GROUP BY campaign HAVING sum(clicks)>=500 AND shortfall>0 ORDER BY shortfall DESC;
