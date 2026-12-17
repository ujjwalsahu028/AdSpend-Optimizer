SELECT channel,sum(revenue) revenue,sum(spend) spend,sum(revenue)*:margin-sum(spend) contribution,
(sum(revenue)*:margin-sum(spend))/nullif(sum(spend),0) roi FROM facts GROUP BY channel ORDER BY roi DESC;
