# Data contract

|Relation|Grain and columns|
|---|---|
|channels|channel_id primary key and unique channel label|
|campaigns|campaign_id primary key, channel_id foreign key, unique campaign label, inclusive start_date and end_date, daily_cap_cents, region, device and segment targeting labels|
|daily_performance|day and campaign_id composite key, spend_cents, impressions (served opportunities including email deliveries), clicks, leads (qualified sessions), conversions (completed checkouts)|
|customers|customer_id synthetic key, first_order_id unique pointer to earliest recorded purchase|
|orders|chronological order_id primary key, customer_id and campaign-day foreign keys, positive amount_cents|
|facts|daily fields with targeting labels, channel, campaign, month, spend and revenue in SGD, purchases counted from orders and acquired counted from first orders|

Dates use ISO calendar strings for 2025. All IDs are integers. Order sequence breaks same-day ties. Target segment describes campaign audience, so the same buyer can appear under different segments. No personal data or cross-device identity evidence exists. Ratios are fractions, ROAS is a multiple, and repeat orders equal purchases less first orders.
