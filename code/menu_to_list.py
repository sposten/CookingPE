"""Turn menu.json into shopping lists, and audit the plan.

python3 menu_to_list.py             audit only
python3 menu_to_list.py --week 1    that week's menu and shopping list(s) as Markdown

The audit fails if: a cooked dish is eaten more than 4 days after it was cooked, portions don't add up,
raw poultry/fish/ground meat waits more than 2 days (other raw cuts more than 5), or anything runs out.
"""
import json, math, sys
from collections import defaultdict
from pe_kitchen import HERE, ING, RECIPES, grams, allergens

MENU = json.loads((HERE / "menu.json").read_text())
DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
AISLES = ["Produce", "Meat & fish", "Dairy case", "Bakery", "Frozen", "Pantry", "Spices"]
RAW_LIMIT = {"short": 2, "long": 5}
COOKED_LIMIT = 4


def ingredients(recipe_id, scale, opts):
    """Total grams of each ingredient in one scaled recipe."""
    need = defaultdict(float)
    if recipe_id not in RECIPES:                 # a reminder, such as reheating the braise
        return need
    for key, g, qty, *_ in RECIPES[recipe_id]["ingredients"]:
        need[ING[key].get("buy_as", key)] += g * scale
    if "swap" in opts:
        old, new, g = opts["swap"]
        need[old] -= g
        need[new] += g
    return need


def run():
    problems, lists, stats, hands_on = [], {}, defaultdict(float), {}
    pantry = defaultdict(float)                  # grams in the kitchen that carry over
    fridge, freezer = {}, {}                     # dish -> [portions, day cooked]
    opened = {}
    for w in MENU["weeks"]:
        n, base = w["n"], (w["n"] - 1) * 7
        # 1. what each shop has to cover
        for shop in w["shops"]:
            need, used_in = defaultdict(float), defaultdict(list)
            lo, hi = shop["days"]

            def add(key, g, why):
                need[key] += g
                if why not in used_in[key]:
                    used_in[key].append(why)

            for d in range(lo, hi + 1):
                for rid, scale, *o in w["days"][d].get("cook", []):
                    for key, g in ingredients(rid, scale, o[0] if o else {}).items():
                        if ING[key].get("free") or ING[key].get("made") or not g:
                            continue
                        add(key, g, f"R{RECIPES[rid]['n']}")
                        raw = ING[key].get("raw")
                        wait = d - shop["day"]
                        if raw and wait > RAW_LIMIT[raw] and key not in w.get("freeze_on_arrival", []):
                            problems.append(f"week {n}: raw {key} waits {wait} days")
            for d, key, g in w.get("extras", []):
                if lo <= d <= hi:
                    add(key, g, DAYS[d] + (" salad" if key == "greens" else " dinner" if key == "egg" else " tacos"))
            if shop["day"] == 0:
                for key, g in MENU["basics"]["items"]:
                    add(key, g, "basics")
            rows = []
            for key, g in need.items():
                have = pantry[key] if ING[key].get("carry") else 0
                size, label = ING[key]["pack"]
                packs = max(0, math.ceil((g - have) / size - 0.02))     # a 2% shortfall isn't worth a second pack
                after = have + packs * size - g
                if after < -0.02 * size - 1:
                    problems.append(f"week {n}: short of {key}")
                pantry[key] = max(after, 0) if ING[key].get("carry") else 0
                rows.append((key, g, have, packs, label, used_in[key]))
                stats["packs"] += packs
            lists[n, shop["title"]] = rows
        # 2. cook, eat, freeze, and check ages and portions
        for d, day in enumerate(w["days"]):
            today = base + d
            hands_on[today] = sum(RECIPES[r]["hands_on"] for r, *_ in day.get("cook", []) if r in RECIPES)
            for rid, scale, *o in day.get("cook", []):
                if rid not in RECIPES:
                    continue
                clock = today
                for key, g in ingredients(rid, scale, o[0] if o else {}).items():
                    if key == "cooked_rice":
                        portions = g / 200
                        stats["used as an ingredient"] += portions
                        fridge["rice"][0] -= portions
                        clock = fridge["rice"][1]        # fried rice inherits the rice's age
                        if today - clock > 2:
                            problems.append(f"day {today}: rice too old to fry")
                    if key == "carcass" and today - fridge["roast_chicken"][1] > COOKED_LIMIT:
                        problems.append(f"day {today}: carcass too old")
                    if key == "stock":
                        freezer["stock"][0] -= g / 240
                left = fridge.get(rid)
                if left and left[0] > 0.01:
                    problems.append(f"day {today}: {rid} cooked again with {left[0]} portions left")
                fridge[rid] = [RECIPES[rid]["serves"] * scale, clock]
                stats["portions cooked"] += RECIPES[rid]["serves"] * scale if rid not in ("stock", "vinaigrette") else 0
            for meal, dish, p in day.get("eat", []):
                store, name = (freezer, dish[7:]) if dish.startswith("frozen:") else (fridge, dish)
                if name not in store or store[name][0] < p - 0.01:
                    problems.append(f"day {today}: not enough {dish}"); continue
                age = today - store[name][1]
                if store is fridge and age > COOKED_LIMIT:
                    problems.append(f"day {today}: {dish} is {age} days old")
                if store is fridge:
                    stats["oldest"] = max(stats["oldest"], age)
                store[name][0] -= p
                stats["portions eaten"] += p if name != "vinaigrette" else 0
            for name, p in day.get("freeze", []):
                fridge[name][0] -= p
                freezer[name] = [freezer.get(name, [0])[0] + p, today]
            for name, (p, cooked) in fridge.items():
                if p > 0.01 and today - cooked >= COOKED_LIMIT:
                    problems.append(f"day {today}: {p:g} portions of {name} going to waste")
    left = {k: v[0] for k, v in fridge.items() if v[0] > 0.01}
    frozen = {k: v[0] for k, v in freezer.items() if v[0] > 0.01}
    # 3. every portion has to be somewhere: eaten, fried, or left over
    sides = lambda d: sum(v for k, v in d.items() if k not in ("stock", "vinaigrette"))
    gap = stats["portions cooked"] - stats["portions eaten"] - stats["used as an ingredient"] - sides(left) - sides(frozen)
    if abs(gap) > 0.01:
        problems.append(f"{gap:g} portions unaccounted for")
    return problems, lists, stats, left, frozen, hands_on


def dish_name(dish):
    icy = dish.startswith("frozen:")
    r = RECIPES[dish[7:] if icy else dish]
    return f"{r['title']} (R{r['n']}{', freezer' if icy else ''})"


def menu_table(w):
    out = ["| Day | Cook | Lunch | Dinner |", "| :--- | :--- | :--- | :--- |"]
    for d, day in enumerate(w["days"]):
        cook = "; ".join(RECIPES[r]["title"] + ("" if s == 1 else f" ×{s:g}") for r, s, *_ in day.get("cook", []) if r in RECIPES)
        cells = {}
        for meal in ("lunch", "dinner"):
            got = [dish_name(x) for m, x, p in day["eat"] if m == meal and x != "vinaigrette"]
            cells[meal] = " + ".join(got) or day.get("flex", {}).get(meal, "Sandwiches")
        note = f" ({day['note']})" if day.get("note") else ""
        lnote = f" ({day['lunch_note']})" if day.get("lunch_note") else ""
        out.append(f"| **{DAYS[d]}** | {cook or '—'} | {cells['lunch']}{lnote} | {cells['dinner']}{note} |")
    return "\n".join(out)


def plural(packs, label):
    if packs == 0:
        return "have it"
    if packs == 1 or label[0].isdigit() or label[0] in "¼½¾":
        return label if packs == 1 else f"{packs} × {label}" + ("s" if label.endswith(("bag", "can")) else "")
    head, _, tail = label.partition(" (")
    if head == "dozen":
        return f"{packs} dozen"
    head = head[:-1] + "ves" if head == "loaf" else head + ("es" if head.endswith(("ch", "x")) else "s")
    return f"{packs} {head}" + (f" ({tail}" if tail else "")


def list_table(rows):
    buy = [r for r in rows if r[3]]
    have = [r for r in rows if not r[3]]
    out = ["| Aisle | Item | Need | Buy | For |", "| :--- | :--- | ---: | :--- | :--- |"]
    for aisle in AISLES:
        shown = f"**{aisle}**"
        for key, g, had, packs, label, why in sorted((r for r in buy if ING[r[0]]["aisle"] == aisle), key=lambda r: ING[r[0]]["name"]):
            nm = ING[key].get("buy_name", ING[key]["name"])
            out.append(f"| {shown} | {nm[0].upper() + nm[1:]} | {grams(g)} | {plural(packs, label)} | {', '.join(sorted(why, key=lambda x: int(x[1:]) if x[1:].isdigit() else 99))} |")
            shown = ""
    text = "\n".join(out)
    if have:
        text += "\n\n**Already in the kitchen (check, don't buy):** " + "; ".join(
            f"{ING[k]['name']} ({grams(g)})" for k, g, *_ in sorted(have, key=lambda r: ING[r[0]]["name"])) + "."
    return text


if __name__ == "__main__":
    problems, lists, stats, left, frozen, hands_on = run()
    if "--week" in sys.argv:
        n = int(sys.argv[sys.argv.index("--week") + 1])
        print(menu_table(MENU["weeks"][n - 1]))
        for (wk, title), rows in lists.items():
            if wk == n:
                print(f"\n{title}\n\n{list_table(rows)}")
    else:
        print(f"Portions cooked: {stats['portions cooked']:g}   eaten: {stats['portions eaten']:g}   turned into fried rice: {stats['used as an ingredient']:g}")
        print(f"Oldest leftover eaten: {stats['oldest']:g} days")
        print("Left in the fridge after the party:", ", ".join(f"{RECIPES[k]['title']} {v:g}" for k, v in left.items()))
        print("Left in the freezer:", ", ".join(f"{RECIPES[k]['title']} {v:g}" for k, v in frozen.items()) or "nothing")
        for w in range(4):
            h = [hands_on[w * 7 + d] for d in range(7)]
            print(f"Week {w + 1} hands-on minutes, Sun-Sat: {h}  total {sum(h)}")
        print("PROBLEMS:" if problems else "No problems found.")
        for p in problems:
            print("  -", p)
    sys.exit(bool(problems))
