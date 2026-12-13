from generate_data import build_dataset
data = build_dataset()

orders = data["orders"]
LINE = "-" * 78


def heading(text):
    print()
    print(LINE)
    print(text)
    print(LINE)


# ---------------------------------------------------------------- Task 1
def day_part(hour):
    if hour <= 10:
        return "Morning"
    elif hour <= 15:
        return "Afternoon"
    elif hour <= 20:
        return "Evening"
    else:
        return "Late night"


heading("Task 1 - Day parts")
for h in (6, 10, 11, 15, 16, 20, 21, 23):
    print("hour {:>2} -> {}".format(h, day_part(h)))
mismatch = 0
for o in orders:
    if o["day_part"] != day_part(o["order_hour"]):
        mismatch += 1
print("Orders whose stored day_part differs from day_part(order_hour):", mismatch)

# ---------------------------------------------------------------- Task 2
heading("Task 2 - Look-ups and the store with no orders")
store_info = {}
cluster_name_of = {}
for c in data["clusters"]:
    cluster_name_of[c["cluster_id"]] = (c["cluster_name"], c["city"])
for s in data["dark_stores"]:
    cname, city = cluster_name_of[s["cluster_id"]]
    store_info[s["store_id"]] = (s["store_name"], cname, city)
category_name = {}
for c in data["categories"]:
    category_name[c["category_id"]] = c["category_name"]

stores_with_orders = set()
for o in orders:
    stores_with_orders.add(o["store_id"])
print("Stores with no orders:")
for sid in store_info:
    if sid not in stores_with_orders:
        print("  store_id {} -> {}".format(sid, store_info[sid]))
print("Total orders loaded:", len(orders))


# ---------------------------------------------------------------- Task 3
def segment_stats(rows):
    n = len(rows)
    compliant = 0
    total = 0
    for r in rows:
        if r["delivery_minutes"] <= 10:
            compliant += 1
        total += r["delivery_minutes"]
    compliance_pct = 100.0 * compliant / n
    mean_delivery = total / n
    squared = 0.0
    counts = {}
    for r in rows:
        squared += (r["delivery_minutes"] - mean_delivery) ** 2
        v = r["delivery_minutes"]
        counts[v] = counts.get(v, 0) + 1
    std_dev = (squared / n) ** 0.5
    best_value = None
    best_count = -1
    for v in counts:
        if counts[v] > best_count or (counts[v] == best_count and v < best_value):
            best_value = v
            best_count = counts[v]
    return (n, compliance_pct, mean_delivery, std_dev, best_value)


heading("Task 3 - segment_stats on all orders")
overall = segment_stats(orders)
print("(n, compliance_pct, mean_delivery, std_dev, mode) =")
print("({}, {:.1f}, {:.2f}, {:.2f}, {})".format(*overall))
disagree = 0
for o in orders:
    flag = 1 if o["delivery_minutes"] <= 10 else 0
    if flag != o["within_10_min"]:
        disagree += 1
print("Orders whose computed compliant flag disagrees with within_10_min:", disagree)

# ---------------------------------------------------------------- Task 4
by_hour = {}
by_cluster = {}
by_category = {}
by_daypart = {}
for o in orders:
    cname, city = store_info[o["store_id"]][1], store_info[o["store_id"]][2]
    by_hour.setdefault(o["order_hour"], []).append(o)
    by_cluster.setdefault(cname, []).append(o)
    by_category.setdefault(category_name[o["category_id"]], []).append(o)
    by_daypart.setdefault(o["day_part"], []).append(o)

ROW = "{:<30} {:>7} {:>11} {:>8} {:>8} {:>5}"


def print_table(title, groups, keys):
    print()
    print(title)
    print(ROW.format("segment", "orders", "compliance%", "mean", "std", "mode"))
    for k in keys:
        n, comp, mean, sd, mode = segment_stats(groups[k])
        print(ROW.format(str(k), n, "{:.1f}".format(comp), "{:.2f}".format(mean),
                         "{:.2f}".format(sd), mode))


heading("Task 4 - Segment tables")
print_table("By order_hour", by_hour, sorted(by_hour))
print_table("By cluster_name", by_cluster, sorted(by_cluster))
print_table("By category_name", by_category, sorted(by_category))
print_table("By day_part", by_daypart,
            [k for k in ["Morning", "Afternoon", "Evening", "Late night"] if k in by_daypart])

low_hour = None
high_hour = None
for h in sorted(by_hour):
    if len(by_hour[h]) >= 100:
        comp = segment_stats(by_hour[h])[1]
        if low_hour is None or comp < low_hour[1]:
            low_hour = (h, comp)
        if high_hour is None or comp > high_hour[1]:
            high_hour = (h, comp)
print()
print("Among hours with at least 100 orders:")
print("  lowest compliance : hour {} ({:.1f}%)".format(low_hour[0], low_hour[1]))
print("  highest compliance: hour {} ({:.1f}%)".format(high_hour[0], high_hour[1]))

# ---------------------------------------------------------------- Task 5
heading("Task 5 - Cells and the three bottleneck patterns")
cells = {}
for o in orders:
    key = (store_info[o["store_id"]][1], o["day_part"])
    cells.setdefault(key, []).append(o)

CELL_ROW = "{:<30} {:<11} {:>7} {:>11} {:>8} {:>8} {:>5}"
print("All cells:")
print(CELL_ROW.format("cluster_name", "day_part", "orders", "compliance%", "mean", "std", "mode"))
cell_stats = {}
for key in sorted(cells):
    st = segment_stats(cells[key])
    cell_stats[key] = st
    print(CELL_ROW.format(key[0], key[1], st[0], "{:.1f}".format(st[1]),
                          "{:.2f}".format(st[2]), "{:.2f}".format(st[3]), st[4]))
print("Number of cells:", len(cells))

qualifying = []
for key in cell_stats:
    if cell_stats[key][0] >= 100:
        qualifying.append(key)
print("Qualifying cells (>= 100 orders):", len(qualifying))

top3 = []
remaining = list(qualifying)
for _ in range(3):
    worst = None
    for key in remaining:
        if worst is None or cell_stats[key][1] < cell_stats[worst][1]:
            worst = key
    top3.append(worst)
    remaining.remove(worst)


def late_count(rows):
    c = 0
    for r in rows:
        if r["delivery_minutes"] > 10:
            c += 1
    return c


print()
print("Three bottleneck patterns (lowest compliance first):")
for rank, key in enumerate(top3, start=1):
    st = cell_stats[key]
    print("  rank {}: {} | {} | orders {} | compliance {:.1f}% | late orders {}".format(
        rank, key[0], key[1], st[0], st[1], late_count(cells[key])))

non_q = []
for key in cell_stats:
    if cell_stats[key][0] < 100:
        non_q.append(key)
if non_q:
    low = None
    for key in non_q:
        if low is None or cell_stats[key][1] < cell_stats[low][1]:
            low = key
    print()
    print("Lowest-compliance cell among NON-qualifying cells: {} | {} | orders {} | compliance {:.1f}%".format(
        low[0], low[1], cell_stats[low][0], cell_stats[low][1]))
else:
    print()
    print("No non-qualifying cells.")

# ---------------------------------------------------------------- Task 7
heading("Task 7 - Which stage is slow, and is a category responsible?")


def mean_of(rows, field):
    total = 0
    for r in rows:
        total += r[field]
    return total / len(rows)


all_pick = mean_of(orders, "pick_minutes")
all_ride = mean_of(orders, "ride_minutes")
print("All orders: mean pick {:.2f}, mean ride {:.2f}".format(all_pick, all_ride))

for rank, key in enumerate(top3, start=1):
    rows = cells[key]
    cell_comp = cell_stats[key][1]
    pick = mean_of(rows, "pick_minutes")
    ride = mean_of(rows, "ride_minutes")
    pick_ex = pick - all_pick
    ride_ex = ride - all_ride
    if pick_ex >= 0.5 and pick_ex > ride_ex:
        stage = "picking"
    elif ride_ex >= 0.5 and ride_ex > pick_ex:
        stage = "riding"
    else:
        stage = "neither"
    print()
    print("Pattern {}: {} | {}".format(rank, key[0], key[1]))
    print("  mean pick {:.2f} (excess {:+.2f}), mean ride {:.2f} (excess {:+.2f}) -> stage: {}".format(
        pick, pick_ex, ride, ride_ex, stage))
    cat_rows = {}
    for r in rows:
        cat_rows.setdefault(category_name[r["category_id"]], []).append(r)
    category_driven = False
    driver = None
    for cname in sorted(cat_rows):
        if len(cat_rows[cname]) >= 20:
            st = segment_stats(cat_rows[cname])
            gap = cell_comp - st[1]
            print("  category {:<22} orders {:>4}  compliance {:>5.1f}%  gap {:+.1f}".format(
                cname, st[0], st[1], gap))
            if gap >= 20:
                category_driven = True
                driver = cname
    print("  category-driven:", "yes" if category_driven else "no")
    if category_driven:
        in_cat = cat_rows[driver]
        others = []
        for r in rows:
            if category_name[r["category_id"]] != driver:
                others.append(r)
        print("  mean pick minutes of {}: {:.2f}  vs other orders in the cell: {:.2f}".format(
            driver, mean_of(in_cat, "pick_minutes"), mean_of(others, "pick_minutes")))

# ---------------------------------------------------------------- Task 8
heading("Task 8 - Is the decline only these three cells?")
top3_set = set(top3)
cities = ["Bengaluru", "Mumbai"]


def window_stats(rows, weeks):
    sel = []
    for r in rows:
        if r["order_week"] in weeks:
            sel.append(r)
    st = segment_stats(sel)
    return st[0], st[1]


for city in cities:
    city_rows = []
    outside_rows = []
    for o in orders:
        info = store_info[o["store_id"]]
        if info[2] == city:
            city_rows.append(o)
            if (info[1], o["day_part"]) not in top3_set:
                outside_rows.append(o)
    print()
    print(city)
    for label, rows in [("all orders", city_rows), ("outside the three patterns", outside_rows)]:
        n1, c1 = window_stats(rows, {1, 2})
        n2, c2 = window_stats(rows, {7, 8})
        print("  {:<28} weeks 1-2: {:>4} orders, {:>5.1f}%   weeks 7-8: {:>4} orders, {:>5.1f}%   fall: {:+.1f} points".format(
            label, n1, c1, n2, c2, c1 - c2))