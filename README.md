# Blinkit Quick-Commerce Delivery Bottleneck Diagnosis

Synthetic-data project (Industry Project 1). All figures below come from the code and queries in this repository.

## Setup and reproduction

- Python version: 3.12 (3.9 or newer is required)
- MySQL version: MySQL Community Server 8.0 or later, with MySQL Workbench <!--- MySQL version: MySQL Community Server 8.0, with MySQL Workbench 8.0 CE  -->

Order the files were run:

1. `python3 generate_data.py` (writes `load_data.sql`)
2. `schema.sql` in MySQL Workbench
3. `load_data.sql` in the same session (after `schema.sql`)
4. `queries.sql` (Parts A and C and D1-H2)
5. `python3 analysis.py` (Part B)

Printed table counts from `generate_data.py`:

```text
{'clusters': 8, 'dark_stores': 17, 'categories': 6, 'orders': 4947}
```

Self-check sums on the loaded `orders` table: `SUM(delivery_minutes)` = 45822 and `SUM(order_value_inr)` = 1826582 (both equal the expected values).

## Part A

### A3 - row counts and sums

| table | COUNT(*) |
|---|---|
| clusters | 8 |
| dark_stores | 17 |
| categories | 6 |
| orders | 4947 |


| sum_delivery_minutes | sum_order_value_inr |
|---|---|
| 45822 | 1826582 |


### A4a - orders whose store does not exist

| orders_without_store |
|---|
| 0 |


### A4b - order count per store (COUNT(orders.order_id))

| store_id | store_name | order_count |
|---|---|---|
| 17 | Thane East Pilot DS-17 | 0 |
| 16 | Bannerghatta DS-16 | 197 |
| 8 | Mulund DS-8 | 206 |
| 7 | Thane West DS-7 | 241 |
| 15 | Electronic City DS-15 | 242 |
| 6 | Nerul DS-6 | 267 |
| 3 | Colaba DS-3 | 284 |
| 14 | MG Road DS-14 | 308 |
| 12 | Marathahalli DS-12 | 309 |
| 5 | Vashi DS-5 | 322 |
| 4 | Worli DS-4 | 331 |
| 11 | Whitefield DS-11 | 337 |
| 1 | Andheri West DS-1 | 339 |
| 10 | HSR Layout DS-10 | 352 |
| 13 | Indiranagar DS-13 | 378 |
| 2 | Bandra West DS-2 | 413 |
| 9 | Koramangala DS-9 | 421 |


Store 17 (Thane East Pilot DS-17) is the only store with 0 orders.


### A4c - same query with COUNT(*)

| store_id | store_name | row_count |
|---|---|---|
| 17 | Thane East Pilot DS-17 | 1 |
| 16 | Bannerghatta DS-16 | 197 |
| 8 | Mulund DS-8 | 206 |
| 7 | Thane West DS-7 | 241 |
| 15 | Electronic City DS-15 | 242 |
| 6 | Nerul DS-6 | 267 |
| 3 | Colaba DS-3 | 284 |
| 14 | MG Road DS-14 | 308 |
| 12 | Marathahalli DS-12 | 309 |
| 5 | Vashi DS-5 | 322 |
| 4 | Worli DS-4 | 331 |
| 11 | Whitefield DS-11 | 337 |
| 1 | Andheri West DS-1 | 339 |
| 10 | HSR Layout DS-10 | 352 |
| 13 | Indiranagar DS-13 | 378 |
| 2 | Bandra West DS-2 | 413 |
| 9 | Koramangala DS-9 | 421 |


The zero-order store shows 1 because the LEFT JOIN keeps the store row and fills the order columns with NULL, and COUNT(*) counts rows, including that single all-NULL row. COUNT(orders.order_id) counts only non-NULL order ids, so it correctly returns 0 for a store that has no orders.


### A5 - transaction demonstration

```sql
START TRANSACTION;
SELECT COUNT(*) AS store16_week8_orders FROM orders WHERE store_id = 16 AND order_week = 8;
DELETE FROM orders WHERE store_id = 16 AND order_week = 8;
SELECT COUNT(*) AS total_orders_after_delete FROM orders;
ROLLBACK;
SELECT COUNT(*) AS total_orders_after_rollback FROM orders;
```

| store16_week8_orders | total_orders_after_delete | total_orders_after_rollback |
|---|---|---|
| 33 | 4914 | 4947 |


The total after the delete (4914) is smaller than 4947 by exactly 33, and ROLLBACK restores 4947. Workbench Safe Updates did not block the DELETE, so no setting had to be changed.

## Part B output

Full unedited output of `python3 analysis.py`:

```text
------------------------------------------------------------------------------
Task 1 - Day parts
------------------------------------------------------------------------------
hour  6 -> Morning
hour 10 -> Morning
hour 11 -> Afternoon
hour 15 -> Afternoon
hour 16 -> Evening
hour 20 -> Evening
hour 21 -> Late night
hour 23 -> Late night
Orders whose stored day_part differs from day_part(order_hour): 0

------------------------------------------------------------------------------
Task 2 - Look-ups and the store with no orders
------------------------------------------------------------------------------
Stores with no orders:
  store_id 17 -> ('Thane East Pilot DS-17', 'Thane-Mulund', 'Mumbai')
Total orders loaded: 4947

------------------------------------------------------------------------------
Task 3 - segment_stats on all orders
------------------------------------------------------------------------------
(n, compliance_pct, mean_delivery, std_dev, mode) =
(4947, 76.7, 9.26, 2.08, 9)
Orders whose computed compliant flag disagrees with within_10_min: 0

------------------------------------------------------------------------------
Task 4 - Segment tables
------------------------------------------------------------------------------

By order_hour
segment                         orders compliance%     mean      std  mode
6                                   61        77.0     8.95     1.79     9
7                                  116        86.2     8.84     1.60    10
8                                  291        77.0     9.27     2.02     9
9                                  391        73.9     9.32     2.19     9
10                                 222        76.6     9.35     2.04     9
11                                 239        80.3     9.03     1.88     9
12                                 320        79.7     9.09     1.91     8
13                                 363        77.7     9.08     2.02     9
14                                 226        84.1     9.05     1.88     9
15                                 190        81.6     9.14     1.65     9
16                                 255        75.3     9.45     2.37    10
17                                 273        74.7     9.49     2.35     8
18                                 428        72.9     9.41     2.23     9
19                                 559        73.2     9.43     2.25     9
20                                 446        74.7     9.39     2.22     8
21                                 306        75.8     9.23     1.84     9
22                                 170        82.9     8.99     1.77     9
23                                  91        71.4     9.30     1.95     9

By cluster_name
segment                         orders compliance%     mean      std  mode
Andheri-Bandra West                752        52.5    10.63     2.62    10
Electronic City-Bannerghatta       439        80.0     9.21     1.59     9
Indiranagar-CBD                    686        89.9     8.46     1.64     9
Koramangala-HSR                    773        78.3     9.13     2.01     8
Navi Mumbai                        589        82.9     9.01     1.60     9
South Mumbai                       615        92.0     8.27     1.62     8
Thane-Mulund                       447        75.2     9.32     1.90     9
Whitefield-Marathahalli            646        67.2     9.85     2.08     9

By category_name
segment                         orders compliance%     mean      std  mode
Dairy and Eggs                     923        77.4     9.24     2.03     9
Fresh Produce                     1158        73.1     9.41     2.21     9
Home and Cleaning                  552        77.0     9.36     2.08     9
Personal Care                      523        80.7     9.10     2.01     9
Snacks and Beverages              1012        78.3     9.11     2.09     9
Staples and Grains                 779        76.0     9.31     1.96     9

By day_part
segment                         orders compliance%     mean      std  mode
Morning                           1081        76.8     9.24     2.04     9
Afternoon                         1338        80.3     9.08     1.90     9
Evening                           1961        73.9     9.43     2.27     9
Late night                         567        77.2     9.17     1.84     9

Among hours with at least 100 orders:
  lowest compliance : hour 18 (72.9%)
  highest compliance: hour 7 (86.2%)

------------------------------------------------------------------------------
Task 5 - Cells and the three bottleneck patterns
------------------------------------------------------------------------------
All cells:
cluster_name                   day_part     orders compliance%     mean      std  mode
Andheri-Bandra West            Afternoon       205        82.0     9.12     1.68    10
Andheri-Bandra West            Evening         294         9.2    13.04     1.83    13
Andheri-Bandra West            Late night       87        79.3     9.14     1.72     9
Andheri-Bandra West            Morning         166        78.9     9.00     1.77     9
Electronic City-Bannerghatta   Afternoon       125        76.0     9.34     1.63     9
Electronic City-Bannerghatta   Evening         181        81.8     9.10     1.58     9
Electronic City-Bannerghatta   Late night       54        79.6     9.24     1.43     9
Electronic City-Bannerghatta   Morning          79        82.3     9.22     1.65     9
Indiranagar-CBD                Afternoon       177        91.0     8.55     1.62     9
Indiranagar-CBD                Evening         271        89.7     8.45     1.66     8
Indiranagar-CBD                Late night       82        84.1     8.61     1.77     8
Indiranagar-CBD                Morning         156        92.3     8.29     1.54     8
Koramangala-HSR                Afternoon       214        59.8     9.99     2.58     8
Koramangala-HSR                Evening         293        83.6     8.78     1.73     8
Koramangala-HSR                Late night       94        85.1     8.94     1.43     8
Koramangala-HSR                Morning         172        88.4     8.79     1.53     9
Navi Mumbai                    Afternoon       158        80.4     9.17     1.61     8
Navi Mumbai                    Evening         238        82.8     8.96     1.60     9
Navi Mumbai                    Late night       71        85.9     8.72     1.65     9
Navi Mumbai                    Morning         122        84.4     9.07     1.50     9
South Mumbai                   Afternoon       174        94.8     8.10     1.60     8
South Mumbai                   Evening         260        91.9     8.26     1.59     8
South Mumbai                   Late night       56        91.1     8.45     1.55     9
South Mumbai                   Morning         125        88.8     8.46     1.71     9
Thane-Mulund                   Afternoon       111        82.9     8.98     1.67     9
Thane-Mulund                   Evening         177        85.3     8.90     1.61     9
Thane-Mulund                   Late night       49        10.2    12.08     1.64    11
Thane-Mulund                   Morning         110        80.0     9.11     1.60     9
Whitefield-Marathahalli        Afternoon       174        79.3     9.22     1.63     9
Whitefield-Marathahalli        Evening         247        81.0     9.26     1.57    10
Whitefield-Marathahalli        Late night       74        81.1     9.09     1.47     9
Whitefield-Marathahalli        Morning         151        23.8    11.90     2.22    12
Number of cells: 32
Qualifying cells (>= 100 orders): 23

Three bottleneck patterns (lowest compliance first):
  rank 1: Andheri-Bandra West | Evening | orders 294 | compliance 9.2% | late orders 267
  rank 2: Whitefield-Marathahalli | Morning | orders 151 | compliance 23.8% | late orders 115
  rank 3: Koramangala-HSR | Afternoon | orders 214 | compliance 59.8% | late orders 86

Lowest-compliance cell among NON-qualifying cells: Thane-Mulund | Late night | orders 49 | compliance 10.2%

------------------------------------------------------------------------------
Task 7 - Which stage is slow, and is a category responsible?
------------------------------------------------------------------------------
All orders: mean pick 3.86, mean ride 5.40

Pattern 1: Andheri-Bandra West | Evening
  mean pick 7.59 (excess +3.73), mean ride 5.45 (excess +0.05) -> stage: picking
  category Dairy and Eggs         orders   46  compliance   6.5%  gap +2.7
  category Fresh Produce          orders   71  compliance   9.9%  gap -0.7
  category Home and Cleaning      orders   36  compliance  13.9%  gap -4.7
  category Personal Care          orders   36  compliance  11.1%  gap -1.9
  category Snacks and Beverages   orders   61  compliance   6.6%  gap +2.6
  category Staples and Grains     orders   44  compliance   9.1%  gap +0.1
  category-driven: no

Pattern 2: Whitefield-Marathahalli | Morning
  mean pick 3.58 (excess -0.28), mean ride 8.32 (excess +2.92) -> stage: riding
  category Dairy and Eggs         orders   34  compliance  20.6%  gap +3.3
  category Fresh Produce          orders   37  compliance  29.7%  gap -5.9
  category Snacks and Beverages   orders   34  compliance  20.6%  gap +3.3
  category-driven: no

Pattern 3: Koramangala-HSR | Afternoon
  mean pick 4.83 (excess +0.97), mean ride 5.16 (excess -0.25) -> stage: picking
  category Dairy and Eggs         orders   32  compliance  90.6%  gap -30.8
  category Fresh Produce          orders   71  compliance   8.5%  gap +51.4
  category Home and Cleaning      orders   25  compliance  76.0%  gap -16.2
  category Personal Care          orders   20  compliance  95.0%  gap -35.2
  category Snacks and Beverages   orders   42  compliance  88.1%  gap -28.3
  category Staples and Grains     orders   24  compliance  75.0%  gap -15.2
  category-driven: yes
  mean pick minutes of Fresh Produce: 7.52  vs other orders in the cell: 3.49

------------------------------------------------------------------------------
Task 8 - Is the decline only these three cells?
------------------------------------------------------------------------------

Bengaluru
  all orders                   weeks 1-2:  562 orders,  84.9%   weeks 7-8:  698 orders,  72.6%   fall: +12.2 points
  outside the three patterns   weeks 1-2:  475 orders,  89.1%   weeks 7-8:  590 orders,  78.0%   fall: +11.1 points

Mumbai
  all orders                   weeks 1-2:  574 orders,  80.8%   weeks 7-8:  639 orders,  66.7%   fall: +14.2 points
  outside the three patterns   weeks 1-2:  512 orders,  87.7%   weeks 7-8:  547 orders,  77.5%   fall: +10.2 points
```

### Task 6 - reconciliation with SQL (C5 and C9)

| cell | orders (Python) | orders (SQL) | compliance % (Python) | compliance % (SQL) | late orders (Python) | late orders (SQL) | match |
|---|---|---|---|---|---|---|---|
| Andheri-Bandra West / Evening | 294 | 294 | 9.2 | 9.2 | 267 | 267 | yes |
| Whitefield-Marathahalli / Morning | 151 | 151 | 23.8 | 23.8 | 115 | 115 | yes |
| Koramangala-HSR / Afternoon | 214 | 214 | 59.8 | 59.8 | 86 | 86 | yes |

## Part C

### C1 - by city

| city | orders | compliance_pct | avg_delivery_minutes |
|---|---|---|---|
| Bengaluru | 2544 | 78.9 | 9.15 |
| Mumbai | 2403 | 74.3 | 9.39 |


### C2 - by hour

| order_hour | orders | compliance_pct | avg_delivery_minutes |
|---|---|---|---|
| 6 | 61 | 77.0 | 8.95 |
| 7 | 116 | 86.2 | 8.84 |
| 8 | 291 | 77.0 | 9.27 |
| 9 | 391 | 73.9 | 9.32 |
| 10 | 222 | 76.6 | 9.35 |
| 11 | 239 | 80.3 | 9.03 |
| 12 | 320 | 79.7 | 9.09 |
| 13 | 363 | 77.7 | 9.08 |
| 14 | 226 | 84.1 | 9.05 |
| 15 | 190 | 81.6 | 9.14 |
| 16 | 255 | 75.3 | 9.45 |
| 17 | 273 | 74.7 | 9.49 |
| 18 | 428 | 72.9 | 9.41 |
| 19 | 559 | 73.2 | 9.43 |
| 20 | 446 | 74.7 | 9.39 |
| 21 | 306 | 75.8 | 9.23 |
| 22 | 170 | 82.9 | 8.99 |
| 23 | 91 | 71.4 | 9.3 |


### C3 - by cluster

| cluster_name | city | orders | compliance_pct | avg_delivery_minutes |
|---|---|---|---|---|
| Andheri-Bandra West | Mumbai | 752 | 52.5 | 10.63 |
| Whitefield-Marathahalli | Bengaluru | 646 | 67.2 | 9.85 |
| Thane-Mulund | Mumbai | 447 | 75.2 | 9.32 |
| Koramangala-HSR | Bengaluru | 773 | 78.3 | 9.13 |
| Electronic City-Bannerghatta | Bengaluru | 439 | 80.0 | 9.21 |
| Navi Mumbai | Mumbai | 589 | 82.9 | 9.01 |
| Indiranagar-CBD | Bengaluru | 686 | 89.9 | 8.46 |
| South Mumbai | Mumbai | 615 | 92.0 | 8.27 |


### C4 - by category

| category_name | orders | compliance_pct | avg_delivery_minutes |
|---|---|---|---|
| Fresh Produce | 1158 | 73.1 | 9.41 |
| Staples and Grains | 779 | 76.0 | 9.31 |
| Home and Cleaning | 552 | 77.0 | 9.36 |
| Dairy and Eggs | 923 | 77.4 | 9.24 |
| Snacks and Beverages | 1012 | 78.3 | 9.11 |
| Personal Care | 523 | 80.7 | 9.1 |


### C5 - the three bottleneck patterns

| cluster_name | day_part | orders | compliance_pct | rnk |
|---|---|---|---|---|
| Andheri-Bandra West | Evening | 294 | 9.2 | 1 |
| Whitefield-Marathahalli | Morning | 151 | 23.8 | 2 |
| Koramangala-HSR | Afternoon | 214 | 59.8 | 3 |


### C6 - worst cluster in each city

| city | cluster_name | orders | compliance_pct |
|---|---|---|---|
| Bengaluru | Whitefield-Marathahalli | 646 | 67.2 |
| Mumbai | Andheri-Bandra West | 752 | 52.5 |


### C7 - stores far below the network

| store_id | store_name | orders | compliance_pct |
|---|---|---|---|
| 1 | Andheri West DS-1 | 339 | 52.2 |
| 2 | Bandra West DS-2 | 413 | 52.8 |


### C8 - weekly trend

| city | order_week | orders | compliance_pct |
|---|---|---|---|
| Bengaluru | 1 | 273 | 85.0 |
| Bengaluru | 2 | 289 | 84.8 |
| Bengaluru | 3 | 296 | 83.1 |
| Bengaluru | 4 | 302 | 78.5 |
| Bengaluru | 5 | 339 | 80.2 |
| Bengaluru | 6 | 347 | 77.2 |
| Bengaluru | 7 | 343 | 72.6 |
| Bengaluru | 8 | 355 | 72.7 |
| Mumbai | 1 | 287 | 83.6 |
| Mumbai | 2 | 287 | 78.0 |
| Mumbai | 3 | 297 | 75.8 |
| Mumbai | 4 | 308 | 75.6 |
| Mumbai | 5 | 288 | 74.7 |
| Mumbai | 6 | 297 | 74.7 |
| Mumbai | 7 | 317 | 62.8 |
| Mumbai | 8 | 322 | 70.5 |


### C9 - where the late orders are

| cluster_name | day_part | late_orders | late_order_value_inr |
|---|---|---|---|
| Andheri-Bandra West | Evening | 267 | 100062 |
| Whitefield-Marathahalli | Morning | 115 | 39178 |
| Koramangala-HSR | Afternoon | 86 | 28377 |


### C9b - total late orders

| total_late_orders |
|---|
| 1155 |


### C10 - an index, chosen with reasons

#### C10(a)

| total_rows | distinct_order_id | distinct_store_id | distinct_category_id | distinct_order_hour | distinct_day_part |
|---|---|---|---|---|---|
| 4947 | 4947 | 16 | 6 | 18 | 4 |


| column | distinct values | total rows | selectivity |
|---|---|---|---|
| order_id | 4947 | 4947 | 1.0000 |
| store_id | 16 | 4947 | 0.0032 |
| category_id | 6 | 4947 | 0.0012 |
| order_hour | 18 | 4947 | 0.0036 |
| day_part | 4 | 4947 | 0.0008 |


Among store_id, category_id, order_hour and day_part, day_part has the lowest selectivity (0.0008) as a stand-alone index. A low-selectivity column is a poor stand-alone index because each value matches a large share of the table, so the index narrows the search very little and MySQL would still read a large share of the rows. store_id (0.0032) and order_hour (0.0036) have low selectivity too, so the composite index in (b) is justified by the pair's combined use in filters, not by either column alone.


#### C10(b)

```sql
CREATE INDEX idx_orders_store_hour ON orders (store_id, order_hour);
SHOW INDEX FROM orders;
```

| Key_name | Seq_in_index | Column_name |
|---|---|---|
| idx_orders_store_hour | 1 | store_id |
| idx_orders_store_hour | 2 | order_hour |


#### C10(c)

- `SELECT * FROM orders WHERE store_id = 5`: yes, the index serves it efficiently, because store_id is the leftmost column and the index is used left to right as a prefix.
- `SELECT * FROM orders WHERE store_id = 5 AND order_hour = 19`: yes, this is the best case, because both columns are used in order (store_id first, then order_hour) to find the exact entries.
- `SELECT * FROM orders WHERE order_hour = 19`: no, it cannot use the index efficiently, because order_hour is the second column and the filter skips the leading store_id column, so the index cannot be searched from the left.

## D1 — Diagnosis

### Pattern table

| rank | cluster | city | day part | orders | compliance % | late orders | share of all late orders (%) | slow stage | category-driven |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Andheri-Bandra West | Mumbai | Evening | 294 | 9.2 | 267 | 23.1 | picking | no |
| 2 | Whitefield-Marathahalli | Bengaluru | Morning | 151 | 23.8 | 115 | 10.0 | riding | no |
| 3 | Koramangala-HSR | Bengaluru | Afternoon | 214 | 59.8 | 86 | 7.4 | picking | yes |


Note: Thane-Mulund / Late night has 49 orders and 10.2% compliance. It is excluded by the 100-order rule, but it is worth monitoring.

### Hypothesis tests

**H1 - "In each of the three bottleneck patterns the delay comes from one stage only."**

- Andheri-Bandra West / Evening
  - Hypothesis: the delay comes from one stage only.
  - Test: Part B task 7 (`analysis.py`).
  - Numbers: pick excess +3.73 min, ride excess +0.05 min.
  - Verdict: Confirmed. Only the picking stage is at least 0.5 minute above the network mean.
- Whitefield-Marathahalli / Morning
  - Hypothesis: the delay comes from one stage only.
  - Test: Part B task 7 (`analysis.py`).
  - Numbers: pick excess -0.28 min, ride excess +2.92 min.
  - Verdict: Confirmed. Only the riding stage is at least 0.5 minute above the network mean.
- Koramangala-HSR / Afternoon
  - Hypothesis: the delay comes from one stage only.
  - Test: Part B task 7 (`analysis.py`).
  - Numbers: pick excess +0.97 min, ride excess -0.25 min.
  - Verdict: Confirmed. Only the picking stage is at least 0.5 minute above the network mean.

**H2 - "Fresh Produce orders are slow in every cluster, not in one place only."**

- Hypothesis: Fresh Produce is slow everywhere.
- Test: query `D1-H2` in `queries.sql`.
- Numbers: Fresh Produce 1087 orders at 77.4%; all other categories 3646 orders at 77.4% (both outside Koramangala-HSR / Afternoon); difference 0.1 points.
- Verdict: Rejected. Outside the one cell, Fresh Produce is no slower than any other category, so the Fresh Produce problem is local to Koramangala-HSR in the Afternoon.

Output of `D1-H2`:

| category_group | orders | compliance_pct |
|---|---|---|
| All other categories | 3646 | 77.4 |
| Fresh Produce | 1087 | 77.4 |


**H3 - "The three bottleneck patterns explain the fall in compliance between weeks 1-2 and weeks 7-8 in both cities."**

- Hypothesis: removing the three patterns removes the fall.
- Test: Part B task 8 (`analysis.py`).
- Numbers: Bengaluru fall 12.2 points for all orders, 11.1 points outside the three patterns; Mumbai fall 14.2 points for all orders, 10.2 points outside the three patterns.
- Verdict: Rejected in both cities (Bengaluru: Rejected; Mumbai: Rejected). Removing the patterns removes only 1.2 points of the fall in Bengaluru and 4.0 points in Mumbai, so a clear decline remains that the three fixes will not address. This analysis does not identify the cause of that remaining decline, so it needs its own investigation.

### Diagnosis summary

Three cells drive the slowdown. Andheri-Bandra West in the Evening delivers only 9.2% of 294 orders within 10 minutes; the delay is inside the store (picking) and no single category is responsible. Whitefield-Marathahalli in the Morning is at 23.8% (151 orders); here the rider's journey is slow (riding), again with no category responsible. Koramangala-HSR in the Afternoon is at 59.8% (214 orders); the delay is in picking and is driven by Fresh Produce, which is only 8.5% compliant in that cell against 75-95% for the other categories. Together these cells hold 40.5% of all late orders (468 of 1,155) but only 13.3% of all orders (659 of 4,947). Compliance also fell 12.2 points in Bengaluru and 14.2 in Mumbai between weeks 1-2 and 7-8, and 11.1 and 10.2 points of that fall remain outside these cells, so a separate network-wide investigation is needed.

_(143 words)_

## D2 — Dashboard specification

The dashboard is called Regional Ops Review.

Compliance % in every sheet is the Measure `100 * SUM(within_10_min) / COUNT(*)`.

### Sheet 1 - Weekly compliance by city

- Chart type: line chart
- Fields: `order_week` (Dimension), `city` (Dimension, colour), `compliance_pct` (Measure)
- Horizontal axis: order_week; vertical axis: compliance %; colour: one line per city
- Data: query C8

| order_week | Bengaluru compliance % | Mumbai compliance % |
|---|---|---|
| 1 | 85.0 | 83.6 |
| 2 | 84.8 | 78.0 |
| 3 | 83.1 | 75.8 |
| 4 | 78.5 | 75.6 |
| 5 | 80.2 | 74.7 |
| 6 | 77.2 | 74.7 |
| 7 | 72.6 | 62.8 |
| 8 | 72.7 | 70.5 |

Conclusion: compliance fell in both cities across the eight weeks, so the problem is getting worse, not stable.

### Sheet 2 - Compliance by hour

- Chart type: bar chart
- Fields: `order_hour` (Dimension), `compliance_pct` (Measure)
- Horizontal axis: order_hour; vertical axis: compliance %
- Data: query C2

| order_hour | compliance % |
|---|---|
| 6 | 77.0 |
| 7 | 86.2 |
| 8 | 77.0 |
| 9 | 73.9 |
| 10 | 76.6 |
| 11 | 80.3 |
| 12 | 79.7 |
| 13 | 77.7 |
| 14 | 84.1 |
| 15 | 81.6 |
| 16 | 75.3 |
| 17 | 74.7 |
| 18 | 72.9 |
| 19 | 73.2 |
| 20 | 74.7 |
| 21 | 75.8 |
| 22 | 82.9 |
| 23 | 71.4 |

Conclusion: compliance is lowest in the evening hours (18 and 19 are among the lowest hours with real volume), but no single hour is far below the rest, so hours alone do not locate the problem.

### Sheet 3 - Cluster by day-part heat map

- Chart type: heat map
- Fields: `cluster_name` (Dimension, rows), `day_part` (Dimension, columns), `compliance_pct` (Measure, colour intensity), `orders` (Measure, cell label)
- Rows: cluster_name; columns: day_part; colour: compliance %; label: order count; every cell with fewer than 100 orders is marked with †
- Data: all 32 cells from Part B task 5


| cluster | Morning | Afternoon | Evening | Late night |
|---|---|---|---|---|
| Andheri-Bandra West | 78.9% (166) | 82.0% (205) | 9.2% (294) | 79.3% (87) † |
| Electronic City-Bannerghatta | 82.3% (79) † | 76.0% (125) | 81.8% (181) | 79.6% (54) † |
| Indiranagar-CBD | 92.3% (156) | 91.0% (177) | 89.7% (271) | 84.1% (82) † |
| Koramangala-HSR | 88.4% (172) | 59.8% (214) | 83.6% (293) | 85.1% (94) † |
| Navi Mumbai | 84.4% (122) | 80.4% (158) | 82.8% (238) | 85.9% (71) † |
| South Mumbai | 88.8% (125) | 94.8% (174) | 91.9% (260) | 91.1% (56) † |
| Thane-Mulund | 80.0% (110) | 82.9% (111) | 85.3% (177) | 10.2% (49) † |
| Whitefield-Marathahalli | 23.8% (151) | 79.3% (174) | 81.0% (247) | 81.1% (74) † |


† = fewer than 100 orders. Conclusion: the failures are concentrated in three dark cells (Andheri-Bandra West Evening, Whitefield-Marathahalli Morning, Koramangala-HSR Afternoon); most other cells are healthy.

### Sheet 4 - Where the late orders come from

- Chart type: pie chart
- Fields: `segment` (Dimension, labels), `late_orders` (Measure, segment size)
- Segments: the three bottleneck patterns and "all other cells"; size = late-order count; label = share of all late orders (%)
- Data: C9 and C9b


| segment | late orders | share of all late orders (%) |
|---|---|---|
| Andheri-Bandra West / Evening | 267 | 23.1 |
| Whitefield-Marathahalli / Morning | 115 | 10.0 |
| Koramangala-HSR / Afternoon | 86 | 7.4 |
| All other cells | 687 | 59.5 |


Total late orders (C9b): 1155. Conclusion: three cells holding 13.3% of orders produce 40.5% of late orders, so fixing them is the highest-leverage move.

## D3 — Prioritised fixes

B is the compliance % of all orders outside the three patterns: 3601 compliant of 4288 orders = **84.0%**.

| priority | target cell | evidence | concrete action | target and expected gain | effort | side-effect or risk | how success will be verified |
|---|---|---|---|---|---|---|---|
| 1 | Andheri-Bandra West / Evening | Stage: picking (pick excess +3.73 min, ride excess +0.05 min). Not category-driven. C7 also shows stores 1 and 2 at 52.2% and 52.8%. | Add evening picking capacity at DS-1 and DS-2 (16:00-20:59): extra pickers on shift and pre-assigned pick zones. | Raise cell compliance from 9.2% to 84.0%; expected gain 220 late orders | Medium: needs extra staff and rostering, but no system change | Higher labour cost and idle capacity outside the evening peak. | Re-run C5; watch cell compliance (target 84.0%) and the pick excess in Part B task 7 (target under 0.5 min). |
| 2 | Whitefield-Marathahalli / Morning | Stage: riding (ride excess +2.92 min, pick excess -0.28 min). Not category-driven. | Raise rider supply in Whitefield-Marathahalli 08:00-10:59 with a morning rider incentive and a review of the morning delivery radius at DS-11 and DS-12. | Raise cell compliance from 23.8% to 84.0%; expected gain 91 late orders | Medium: rider incentives and radius changes need ops coordination but no store changes | Incentive cost per order, or riders pulled away from other zones. | Re-run C5; watch cell compliance (target 84.0%) and the ride excess in Part B task 7 (target under 0.5 min). |
| 3 | Koramangala-HSR / Afternoon | Stage: picking (pick excess +0.97 min). Category-driven: Fresh Produce 8.5% compliant (71 orders), mean pick 7.52 min vs 3.49 min for other orders. | Fix Fresh Produce picking at DS-9 and DS-10 (11:00-15:59): dedicated produce picker and a pre-staged produce station for the lunch peak. | Raise cell compliance from 59.8% to 84.0%; expected gain 52 late orders | Low: an internal process change in two stores with no hiring needed beyond re-allocation | Pre-staged produce can be wasted if lunch demand is over-forecast. | Re-run Part B task 7 and C5; watch Fresh Produce compliance in the cell and the cell compliance (target 84.0%). |


### Expected-gain arithmetic

- Priority 1 (Andheri-Bandra West / Evening): 294 x (84.0 - 9.2) / 100 = 219.9, rounded to **220** late orders.
- Priority 2 (Whitefield-Marathahalli / Morning): 151 x (84.0 - 23.8) / 100 = 90.8, rounded to **91** late orders.
- Priority 3 (Koramangala-HSR / Afternoon): 214 x (84.0 - 59.8) / 100 = 51.7, rounded to **52** late orders.

Together the three fixes would recover about 363 of the 1155 late orders over the eight weeks.
