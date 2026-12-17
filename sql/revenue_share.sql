SELECT channel,sum(revenue)/nullif(sum(sum(revenue)) OVER(),0) revenue_share FROM facts GROUP BY channel ORDER BY revenue_share DESC;
