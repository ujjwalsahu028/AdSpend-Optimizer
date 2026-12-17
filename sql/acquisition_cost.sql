SELECT channel,sum(acquired) acquisitions,sum(spend)/nullif(sum(acquired),0) blended_cac FROM facts GROUP BY channel ORDER BY blended_cac NULLS LAST;
