SELECT segment,sum(revenue) revenue FROM facts GROUP BY segment ORDER BY revenue DESC;
