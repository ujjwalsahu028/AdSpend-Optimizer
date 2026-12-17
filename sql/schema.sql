CREATE TABLE channels(channel_id INTEGER PRIMARY KEY, channel TEXT UNIQUE NOT NULL);
CREATE TABLE campaigns(campaign_id INTEGER PRIMARY KEY, channel_id INTEGER NOT NULL REFERENCES channels, campaign TEXT UNIQUE NOT NULL,start_date TEXT NOT NULL,end_date TEXT NOT NULL,daily_cap_cents INTEGER NOT NULL CHECK(daily_cap_cents>0),region TEXT NOT NULL, device TEXT NOT NULL,segment TEXT NOT NULL,CHECK(start_date<=end_date));
CREATE TABLE daily_performance(day TEXT NOT NULL,campaign_id INTEGER NOT NULL REFERENCES campaigns, spend_cents INTEGER NOT NULL CHECK(spend_cents>=0), impressions INTEGER NOT NULL,clicks INTEGER NOT NULL,leads INTEGER NOT NULL,conversions INTEGER NOT NULL,PRIMARY KEY(day,campaign_id), CHECK(impressions>=clicks AND clicks>=leads AND leads>=conversions AND conversions>=0));
CREATE TABLE customers(customer_id INTEGER PRIMARY KEY,first_order_id INTEGER UNIQUE NOT NULL REFERENCES orders DEFERRABLE INITIALLY DEFERRED);
CREATE TABLE orders(order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers,day TEXT NOT NULL,campaign_id INTEGER NOT NULL,amount_cents INTEGER NOT NULL CHECK(amount_cents>0),FOREIGN KEY(day,campaign_id) REFERENCES daily_performance);
CREATE INDEX order_day ON orders(day,campaign_id);
CREATE INDEX order_customer ON orders(customer_id,order_id);
CREATE INDEX campaign_day ON daily_performance(campaign_id,day);
CREATE VIEW facts AS
WITH sales AS (
 SELECT day,campaign_id,count(*) purchases,sum(amount_cents) revenue_cents,
 sum(order_id=first_order_id) acquired FROM orders JOIN customers USING(customer_id)
 GROUP BY day,campaign_id)
SELECT d.*,campaign,channel,device,region,segment,substr(day,1,7) month,
 spend_cents/100.0 spend,coalesce(revenue_cents,0)/100.0 revenue,
 coalesce(acquired,0) acquired,coalesce(purchases,0) purchases
FROM daily_performance d JOIN campaigns USING(campaign_id)
JOIN channels USING(channel_id) LEFT JOIN sales USING(day,campaign_id);
