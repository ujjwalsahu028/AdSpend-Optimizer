WITH totals AS (SELECT channel,campaign,sum(spend) spend,sum(revenue) revenue,
sum(revenue)*:margin-sum(spend) contribution,sum(revenue)/nullif(sum(spend),0) roas FROM facts GROUP BY channel,campaign)
SELECT *,dense_rank() OVER(PARTITION BY channel ORDER BY roas DESC) channel_rank FROM totals ORDER BY roas DESC;
