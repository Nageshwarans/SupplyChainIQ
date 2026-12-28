# SQL query results (run on PostgreSQL)


## Q1: Total revenue, orders and average order value

| total_revenue_gbp | total_orders | avg_order_value_gbp |
|---|---|---|
| 19642692.15 | 39516 | 497.08 |

## Q2: Revenue by month (sales trend)

| year | month | month_name | orders | units_sold | revenue_gbp |
|---|---|---|---|---|---|
| 2009 | 12 | December | 1666 | 425189 | 797738.02 |
| 2010 | 1 | January | 1049 | 390408 | 612271.20 |
| 2010 | 2 | February | 1189 | 381619 | 537893.54 |
| 2010 | 3 | March | 1647 | 525030 | 761665.62 |
| 2010 | 4 | April | 1435 | 366057 | 646233.18 |
| 2010 | 5 | May | 1484 | 395435 | 643474.28 |
| 2010 | 6 | June | 1612 | 406197 | 696439.47 |
| 2010 | 7 | July | 1507 | 337548 | 632983.51 |
| 2010 | 8 | August | 1402 | 471930 | 674036.87 |
| 2010 | 9 | September | 1789 | 583362 | 869224.44 |
| 2010 | 10 | October | 2244 | 619493 | 1094357.68 |
| 2010 | 11 | November | 2719 | 724226 | 1429553.47 |
| 2010 | 12 | December | 1550 | 357523 | 775572.23 |
| 2011 | 1 | January | 1081 | 386736 | 670361.99 |
| 2011 | 2 | February | 1093 | 282622 | 507783.42 |

(25 rows total, first 15 shown)

## Q3: Top 10 countries by revenue

| country | orders | customers | revenue_gbp |
|---|---|---|---|
| United Kingdom | 36184 | 5334 | 16799849.90 |
| EIRE | 581 | 3 | 623414.16 |
| Netherlands | 216 | 22 | 549773.41 |
| Germany | 753 | 107 | 383289.00 |
| France | 598 | 93 | 311090.29 |
| Australia | 89 | 15 | 167800.01 |
| Spain | 144 | 38 | 97766.75 |
| Switzerland | 85 | 22 | 94024.59 |
| Sweden | 99 | 19 | 86319.14 |
| Denmark | 42 | 12 | 67422.69 |

## Q4: UK vs rest of world revenue share

| market | revenue_gbp | share_pct |
|---|---|---|
| Rest of world | 2842842.25 | 14.47 |
| United Kingdom | 16799849.90 | 85.53 |

## Q5: Top 10 products by revenue

| stock_code | description | units_sold | revenue_gbp |
|---|---|---|---|
| 22423 | REGENCY CAKESTAND 3 TIER | 26478 | 330590.32 |
| 85123A | WHITE HANGING HEART T-LIGHT HOLDER | 94719 | 261168.73 |
| 85099B | JUMBO BAG RED RETROSPOT | 97176 | 182680.98 |
| 23843 | PAPER CRAFT , LITTLE BIRDIE | 80995 | 168469.60 |
| 47566 | PARTY BUNTING | 28200 | 148318.28 |
| 84879 | ASSORTED COLOUR BIRD ORNAMENT | 80082 | 129324.49 |
| 22086 | PAPER CHAIN KIT 50'S CHRISTMAS | 35084 | 117760.29 |
| 23166 | MEDIUM CERAMIC TOP STORAGE JAR | 78033 | 81700.92 |
| 79321 | CHILLI LIGHTS | 15841 | 80540.88 |
| 22197 | SMALL POPCORN HOLDER | 88499 | 79520.20 |

## Q6: Top 10 products by units sold

| stock_code | description | units_sold | revenue_gbp |
|---|---|---|---|
| 84077 | WORLD WAR 2 GLIDERS ASSTD DESIGNS | 106139 | 24445.61 |
| 85099B | JUMBO BAG RED RETROSPOT | 97176 | 182680.98 |
| 21212 | PACK OF 72 RETROSPOT CAKE CASES | 94884 | 51825.15 |
| 85123A | WHITE HANGING HEART T-LIGHT HOLDER | 94719 | 261168.73 |
| 22197 | SMALL POPCORN HOLDER | 88499 | 79520.20 |
| 23843 | PAPER CRAFT , LITTLE BIRDIE | 80995 | 168469.60 |
| 84879 | ASSORTED COLOUR BIRD ORNAMENT | 80082 | 129324.49 |
| 23166 | MEDIUM CERAMIC TOP STORAGE JAR | 78033 | 81700.92 |
| 17003 | BROCADE RING PURSE | 70369 | 14766.42 |
| 21977 | PACK OF 60 PINK PAISLEY CAKE CASES | 56061 | 28081.73 |

## Q7: Top 10 customers by spend

| customer_id | orders | monetary_gbp | last_order_date |
|---|---|---|---|
| 18102 | 145 | 580987.04 | 2011-12-09 |
| 14646 | 145 | 526751.52 | 2011-12-08 |
| 14156 | 144 | 303069.88 | 2011-11-30 |
| 14911 | 373 | 272252.79 | 2011-12-08 |
| 17450 | 51 | 244784.25 | 2011-12-01 |
| 13694 | 143 | 195640.69 | 2011-12-06 |
| 17511 | 60 | 172132.87 | 2011-12-07 |
| 16446 | 2 | 168472.50 | 2011-12-09 |
| 16684 | 55 | 147142.77 | 2011-12-05 |
| 12415 | 24 | 144033.37 | 2011-11-15 |

## Q8: Repeat customers - how many ordered more than once

| known_customers | repeat_customers | avg_orders_per_customer |
|---|---|---|
| 5852 | 4234 | 6.25 |

## Q9: Revenue by weekday

| weekday | orders | revenue_gbp |
|---|---|---|
| Thursday | 8167 | 4010016.71 |
| Tuesday | 7147 | 3879933.63 |
| Monday | 6245 | 3416199.72 |
| Wednesday | 7115 | 3375097.71 |
| Friday | 5988 | 3166467.22 |
| Sunday | 4824 | 1785174.11 |
| Saturday | 30 | 9803.05 |

## Q10: Guest checkout share (rows with no customer id)

| sale_rows | guest_rows | guest_share_pct |
|---|---|---|
| 1003214 | 226637 | 22.59 |

## Q11: Monthly revenue growth using LAG

| year | month | revenue_gbp | prev_month_revenue | growth_pct |
|---|---|---|---|---|
| 2009 | 12 | 797738.02 |  |  |
| 2010 | 1 | 612271.20 | 797738.02 | -23.25 |
| 2010 | 2 | 537893.54 | 612271.20 | -12.15 |
| 2010 | 3 | 761665.62 | 537893.54 | 41.60 |
| 2010 | 4 | 646233.18 | 761665.62 | -15.16 |
| 2010 | 5 | 643474.28 | 646233.18 | -0.43 |
| 2010 | 6 | 696439.47 | 643474.28 | 8.23 |
| 2010 | 7 | 632983.51 | 696439.47 | -9.11 |
| 2010 | 8 | 674036.87 | 632983.51 | 6.49 |
| 2010 | 9 | 869224.44 | 674036.87 | 28.96 |
| 2010 | 10 | 1094357.68 | 869224.44 | 25.90 |
| 2010 | 11 | 1429553.47 | 1094357.68 | 30.63 |
| 2010 | 12 | 775572.23 | 1429553.47 | -45.75 |
| 2011 | 1 | 670361.99 | 775572.23 | -13.57 |
| 2011 | 2 | 507783.42 | 670361.99 | -24.25 |

(25 rows total, first 15 shown)

## Q12: Best selling product in each year

| year | stock_code | description | revenue_gbp |
|---|---|---|---|
| 2009 | 85123A | WHITE HANGING HEART T-LIGHT HOLDER | 17255.35 |
| 2010 | 22423 | REGENCY CAKESTAND 3 TIER | 184128.54 |
| 2011 | 23843 | PAPER CRAFT , LITTLE BIRDIE | 168469.60 |
