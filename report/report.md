# Zippto Night Owl: Report

- Live dashboard: https://zippto-night-owl-anjana.streamlit.app
- Code: https://github.com/123Anjana-s/zippto-night-owl

## 1. CFO memo

### Decision
Keep night delivery in all four cities for 8 more weeks, with targets.
Trial 2 night stores (instead of 4) in Gurugram and Hyderabad.
End blanket free delivery at night and test free delivery above ₹599.

### Evidence
1. Night orders lose ₹21.52 each, while day orders earn ₹97.17. Bengaluru (−₹1.77) and Mumbai (−₹9.41) are close to break-even; Gurugram (−₹50.65) and Hyderabad (−₹52.14) are not.
2. In total, nights lost about ₹6.3 lakh in 8 weeks, 84% of it in Gurugram and Hyderabad.
3. Free delivery cut night margin by ₹12.48 per assigned customer (95% CI ₹10.80 to ₹14.16).
4. Its lift in night orders fell from 36.6% in week 1 to about 0% in week 8.

### Risks
- Ending the fee waiver alone may not make nights profitable.
- Orders may fall when the fee returns for smaller baskets.
- Fewer night stores may cause late deliveries or lost orders.
- The ₹599 threshold and the store trial are untested.
- Eight weeks is too short to judge long-term habit.

### Next steps
- A/B test free delivery above ₹599.
- Offer night combos to raise order value (night ₹475, day ₹575).
- Review after 8 weeks: night margin per order at least ₹0, on-time near 80%, repeat rate near 85%.
- Stop or redesign night delivery in cities that fail.

## 2. Data quality

| Issue | Rows affected | Fix |
|---|---|---|
| Exact duplicate rows | 1,133 | Removed |
| Same order logged by app and legacy_pos | 2,569 | Kept one row per order_id and status (app row) |
| Timestamps in UTC (legacy_pos) | 102,224 raw rows | Added 5h30m to get IST |
| Non-standard city spellings | 102,359 raw rows | Trimmed, lower-cased and mapped to 4 cities |
| Test orders (C_TEST_QA, GMV ₹1) | 917 raw, 900 after de-duplication | Removed |
| Refunds as negative rows | 10,128 raw rows | Removed the -R suffix and joined to the original order |
| Cancelled orders | 8,793 raw rows | Excluded from delivered orders |

| Stage | Rows |
|---|---|
| Raw | 340,249 |
| After exact duplicates | 339,116 |
| After double logging | 336,547 |
| After test orders | 335,647 |
| Delivered orders only | 316,981 |

## 3. Unit economics (since 28 September 2026)

Margin = 22% × (GMV − discount) + delivery fee − rider cost − ₹7 packaging − night store cost.
Night store cost is ₹2,300 × 16 stores × 56 nights = ₹20,60,800, including nights with no orders.

Average per order, by hour band and city:

| City, band | Orders | GMV | Discount | Net revenue | Rider | Packaging | Store | Margin |
|---|---|---|---|---|---|---|---|---|
| Bengaluru day | 48,679 | 574.42 | 11.70 | 138.80 | 34.81 | 7.00 | 0.00 | 96.98 |
| Bengaluru night | 10,070 | 477.32 | 10.74 | 114.40 | 58.00 | 7.00 | 51.16 | −1.77 |
| Gurugram day | 25,770 | 577.50 | 11.88 | 139.44 | 34.81 | 7.00 | 0.00 | 97.63 |
| Gurugram night | 5,239 | 471.39 | 10.92 | 112.68 | 58.00 | 7.00 | 98.34 | −50.65 |
| Hyderabad day | 25,581 | 575.15 | 11.80 | 138.94 | 34.80 | 7.00 | 0.00 | 97.14 |
| Hyderabad night | 5,061 | 478.21 | 11.08 | 114.66 | 58.00 | 7.00 | 101.80 | −52.14 |
| Mumbai day | 44,353 | 575.08 | 11.62 | 138.96 | 34.82 | 7.00 | 0.00 | 97.14 |
| Mumbai night | 8,973 | 472.94 | 10.77 | 113.01 | 58.00 | 7.00 | 57.42 | −9.41 |
| All day | 144,383 | 575.30 | 11.73 | 138.99 | 34.81 | 7.00 | 0.00 | 97.17 |
| All night | 29,343 | 475.08 | 10.84 | 113.71 | 58.00 | 7.00 | 70.23 | −21.52 |

Amounts are in ₹. Net revenue = 22% × (GMV − discount) + delivery fee.

Night orders are not margin-positive. They earn ₹48.71 before store cost, but store cost is ₹70.23 per night order. The cost sheet formula does not include refunds. Subtracting full refunds gives ₹86.76 (day) and −₹34.44 (night), so the conclusion is the same.

## 4. The 12 questions

Night is 00:00 to 04:00 IST. "Since launch" is on or after 28 September 2026. Table `o` holds delivered, cleaned orders.

| # | Question | Answer |
|---|---|---|
| 1 | Delivered orders | 316,981 |
| 2 | Net GMV by city | Bengaluru ₹3,21,23,771.74; Mumbai ₹2,91,64,027.49; Gurugram ₹1,70,17,372.66; Hyderabad ₹1,68,15,852.52 |
| 3 | Night share of orders | 16.89% |
| 4 | AOV | Night ₹475.08; day ₹575.30 |
| 5 | On-time | Night 80.31%; day 66.58% |
| 6 | Margin per order | Night −₹21.52; day ₹97.17 |
| 7 | Most negative night margin | Hyderabad (−₹52.14) |
| 8 | Night repeat rate | 85.72% |
| 9 | Refund rate | Night 2.72%; day 1.81% |
| 10 | Duplicate rows removed | 3,702 |
| 11 | Raw UTC rows | 102,224 |
| 12 | Night orders per assigned user | Free 0.7467; control 0.6501; lift 14.85% |

### Queries

```sql
-- Setup: o = delivered orders from the cleaned file
CREATE TABLE o AS SELECT * FROM read_csv_auto('../data/orders_final.csv');
CREATE TABLE rider AS SELECT * FROM read_csv_auto('../data/cost_rider_by_hour.csv');
CREATE TABLE stores AS SELECT * FROM read_csv_auto('../data/stores.csv');
CREATE TABLE exp AS SELECT * FROM read_csv_auto('../data/experiment_assignment.csv');
CREATE TABLE raw AS SELECT * FROM read_csv_auto('../data/orders.csv', all_varchar=true);

-- Setup for Q6 and Q7
CREATE TABLE m AS
SELECT city, band, 0.22*(gmv-discount) + delivery_fee - rider_cost_per_order - 7 AS margin
FROM o JOIN rider ON rider.hour = date_part('hour', o.ts) WHERE since_launch;
CREATE TABLE sc AS
SELECT city, COUNT(*)*56*2300 AS cost FROM stores WHERE night_enabled GROUP BY city;

-- Q1
SELECT COUNT(*) FROM o;

-- Q2
SELECT city, ROUND(SUM(gmv - refund), 2) AS net_gmv
FROM o WHERE since_launch GROUP BY city ORDER BY net_gmv DESC;

-- Q3
SELECT ROUND(100.0 * COUNT(*) FILTER (WHERE band='night') / COUNT(*), 2)
FROM o WHERE since_launch;

-- Q4 and Q5
SELECT band, ROUND(AVG(gmv), 2) AS aov,
  ROUND(100 * AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END), 2) AS on_time_pct
FROM o WHERE since_launch GROUP BY band;

-- Q6
SELECT band, ROUND((SUM(margin) - CASE WHEN band='night'
  THEN (SELECT SUM(cost) FROM sc) ELSE 0 END) / COUNT(*), 2)
FROM m GROUP BY band;

-- Q7
SELECT city, ROUND((SUM(margin) - ANY_VALUE(cost)) / COUNT(*), 2) AS night_margin
FROM m JOIN sc USING (city) WHERE band='night' GROUP BY city ORDER BY night_margin;

-- Q8
SELECT ROUND(100.0 * COUNT(*) FILTER (WHERE n >= 2) / COUNT(*), 2)
FROM (SELECT customer_id, COUNT(*) AS n FROM o
      WHERE since_launch AND band='night' GROUP BY customer_id);

-- Q9
SELECT band, ROUND(100*SUM(refund)/SUM(gmv), 2) FROM o WHERE since_launch GROUP BY band;

-- Q10 (raw = orders.csv before cleaning)
SELECT COUNT(*) - COUNT(DISTINCT (order_id, status)) FROM raw;

-- Q11
SELECT COUNT(*) FROM raw WHERE created_at LIKE '%Z';

-- Q12
WITH u AS (
  SELECT e.experiment_group AS grp, e.customer_id, COUNT(o.order_id) AS n
  FROM exp e LEFT JOIN o ON o.customer_id = e.customer_id
    AND o.band='night' AND o.since_launch
  GROUP BY 1, 2),
g AS (SELECT grp, AVG(n) AS per_user FROM u GROUP BY grp)
SELECT f.per_user AS free, c.per_user AS control,
  ROUND(100 * (f.per_user / c.per_user - 1), 2) AS lift_pct
FROM g f, g c WHERE f.grp='free_delivery' AND c.grp='control';
```

## 5. Dashboard

The live dashboard shows orders, GMV, AOV, margin per order, repeat rate and on-time %. It filters by city, hour band, week and experiment group, and has a drill-down table by city, store, week, hour, band or group. It shares each city's weekly night store cost across that week's night orders.

## 6. Experiment: free delivery vs control

**Randomisation.** 21,098 free and 20,902 control customers (chi-square p = 0.339). Before launch, orders per user (p = 0.826) and AOV (p = 0.134) showed no significant difference. Every free night order paid ₹0 and every control night order paid ₹25.

| Metric (since launch) | Free | Control | Difference (95% CI) | p |
|---|---|---|---|---|
| Night conversion | 21.53% | 21.18% | +0.35 points (−0.43 to 1.14) | 0.377 |
| Night orders per user | 0.747 | 0.650 | +0.097 (0.067 to 0.126) | <0.001 |
| Night AOV (night customers) | ₹473.89 | ₹474.34 | −₹0.45 (−6.45 to 5.56) | 0.885 |
| Night margin per user | ₹27.82 | ₹40.30 | −₹12.48 (−14.16 to −10.80) | <0.001 |
| Total margin per user | ₹364.37 | ₹371.84 | −₹7.47 (−13.77 to −1.16) | 0.020 |

Experiment margins exclude store cost and refunds.

**Novelty effect.**

| Week since launch | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Lift in night orders | 36.6% | 27.2% | 12.0% | 14.4% | 10.2% | 12.5% | 7.5% | 0.0% |

Weeks 7 and 8 are not significant. This points to a novelty effect, not a lasting habit.

**Could this be wrong?** The total margin result is much weaker than the night margin result. Eight weeks is short, and week 8 alone is one data point.

**Bonus: daytime ordering.** Free-delivery users placed 3.454 day orders each and control users 3.421 (lift 0.95%, 95% CI of difference −0.026 to 0.091, p = 0.275). There is no clear evidence that free night delivery changed daytime ordering, so it cannot be justified by extra day orders.

## 7. AI judgment

**My approach.** I ran the analysis on my own machine, checked the outputs at each step, deployed the dashboard and chose the direction of the recommendation: keep night delivery in all cities, and limit free delivery by order value.

**Where AI helped.** Claude gave me the step-by-step plan and most of the code, explained the statistics, and helped draft the memo and this report. It also suggested the ₹599 threshold, the store trial and the targets.

**How I checked it.** I checked row counts after each cleaning step and looked at double-logged orders, where app and legacy_pos times differ by exactly 5h30m.

**Where it was wrong.** Claude's query for question 12 gave orders per user for each group but no lift, although the question asks for it. I noticed it was missing and got a corrected query.
