SELECT campaign,sum(impressions-clicks) unclicked,sum(clicks-leads) lost_clicks,sum(leads-conversions) lost_leads FROM facts GROUP BY campaign ORDER BY lost_leads DESC;
