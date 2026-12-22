"""Backward timeline for the week 4 dinner.  python3 timeline.py [--dinner 19:00]

Each task says what it has to be ready for, and the script works back from there.
It then checks the oven (one temperature at a time), the burners, and the number of cooks.
"""
import sys

DINNER = 19 * 60
COOKS, BURNERS = 2, 4
# name: (minutes, needed_by, gap before that (negative = finishes after it), kind, detail)   needed_by: another task, or "dinner"
# kind: hands = someone is busy, oven:TEMP, burner, wait
TASKS = {
    "Dress the salad":               (5,  "dinner", 0,  "hands",    ""),
    "Lift, plate and carry":         (10, "dinner", 0,  "hands",    ""),
    "Roast the vegetables":          (35, "dinner", 10, "oven:425", "two sheet pans, swap racks halfway"),
    "Heat the oven to 425°F":        (15, "Roast the vegetables", 0, "oven:425", ""),
    "Cut and oil the vegetables":    (25, "Roast the vegetables", 0, "hands", ""),
    "Cook the rice ×1.5":            (30, "dinner", 5,  "burner",   "includes 10 minutes of resting, covered"),
    "Reheat the braise":             (40, "dinner", 5,  "burner",   "sauce boiling, meat 165°F"),
    "Simmer the chickpea stew":      (40, "dinner", 5,  "burner",   "add spinach and lemon at the end"),
    "Start the chickpea stew":       (15, "Simmer the chickpea stew", 0, "hands", "onion, spices"),
    "Set table, make vinaigrette":   (25, "Start the chickpea stew", 0, "hands", ""),
    "Bake the crisp":                (50, "dinner", -45, "oven:375", "turn the oven down first; rest 20 minutes before serving"),
    "Assemble the crisp, refrigerate": (30, "Set table, make vinaigrette", 20, "hands", ""),
    "Bake the focaccia":             (25, "Assemble the crisp, refrigerate", 0, "oven:450", ""),
    "Heat the oven to 450°F":        (20, "Bake the focaccia", 0, "oven:450", ""),
    "Second rise":                   (45, "Bake the focaccia", 0, "wait", ""),
    "Shape the focaccia":            (10, "Second rise", 0, "hands", ""),
    "First rise":                    (75, "Shape the focaccia", 0, "wait", "two folds in the first half hour"),
    "Mix the focaccia dough":        (15, "First rise", 0, "hands", ""),
}


def schedule(dinner=DINNER):
    start = {}

    def begin(name):
        if name == "dinner":
            return dinner
        if name not in start:
            mins, before, gap, *_ = TASKS[name]
            start[name] = begin(before) - gap - mins
        return start[name]

    for t in TASKS:
        begin(t)
    return {t: (start[t], start[t] + TASKS[t][0]) for t in TASKS}


def clock(m):
    return f"{(m // 60 - 1) % 12 + 1}:{m % 60:02d}"


def conflicts(plan):
    out, names = [], list(plan)
    for m in range(min(s for s, _ in plan.values()), max(e for _, e in plan.values())):
        on = [n for n in names if plan[n][0] <= m < plan[n][1]]
        temps = {TASKS[n][3] for n in on if TASKS[n][3].startswith("oven")}
        if len(temps) > 1:
            out.append(f"{clock(m)} oven wanted at {sorted(temps)}")
        if sum(TASKS[n][3] == "burner" for n in on) > BURNERS:
            out.append(f"{clock(m)} too many burners")
        if sum(TASKS[n][3] == "hands" for n in on) > COOKS:
            out.append(f"{clock(m)} too many jobs for {COOKS} cooks")
    return out


if __name__ == "__main__":
    when = DINNER
    if "--dinner" in sys.argv:
        h, m = sys.argv[sys.argv.index("--dinner") + 1].split(":")
        when = int(h) * 60 + int(m)
    plan = schedule(when)
    print("| Start | Done | Task | Uses |\n| :--- | :--- | :--- | :--- |")
    for name, (s, e) in sorted(plan.items(), key=lambda x: x[1]):
        kind, detail = TASKS[name][3:]
        use = {"hands": "a cook", "burner": "a burner", "wait": "just time"}.get(kind, "oven")
        print(f"| {clock(s)} | {clock(e)} | {name}{' (' + detail + ')' if detail else ''} | {use} |")
    bad = conflicts(plan)
    print("\nConflicts:", "; ".join(bad) if bad else "none")
    sys.exit(bool(bad))
