"""Rebuild every figure. Needs numpy and matplotlib; imports the kitchen scripts in ../code."""
import math, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch, Polygon, Ellipse, Arc, FancyBboxPatch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
import timeline, menu_to_list

BLUE, ORANGE, INK, GRAY, PALE, SAND = "#2563eb", "#ea580c", "#0f172a", "#64748b", "#dbeafe", "#ffedd5"
plt.rcParams.update({"svg.fonttype": "none", "font.family": "Helvetica, Arial, sans-serif", "font.size": 10.5,
                     "axes.edgecolor": GRAY, "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
plt.rcParams["font.family"] = ["Arial"]


def save(fig, name):
    fig.savefig(HERE / f"{name}.svg", bbox_inches="tight", facecolor="white", metadata={"Date": None})
    plt.close(fig)
    print(name)


def blank(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off"); ax.set_aspect("equal")
    return fig, ax


def arrow(ax, a, b, color=INK, **k):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=12, color=color, lw=1.5, shrinkA=0, shrinkB=0, **k))


# 1. Temperature ladder ------------------------------------------------------------------------------
def ladder():
    fig, ax = plt.subplots(figsize=(6.5, 6.0))
    ax.set_xlim(0, 10); ax.set_ylim(-12, 238); ax.axis("off")
    ax.add_patch(Rectangle((2.6, -8), 1.1, 236, fc="white", ec=INK, lw=1.5))
    ax.add_patch(Rectangle((2.6, 40), 1.1, 100, fc=SAND, ec=ORANGE, hatch="///", lw=1.5))
    ax.text(3.15, 90, "DANGER\nZONE", ha="center", va="center", rotation=90, weight="bold", fontsize=12,
            bbox=dict(fc="white", ec="none", pad=2))
    pts = [(0, "Freezer: 0°F or below"), (40, "Refrigerator: 40°F or below"), (90, "Above 90°F outside: 1 hour, not 2"),
           (140, "Keep hot food at 140°F or above"), (145, "Whole cuts of beef, pork, lamb + 3 min rest; fish"),
           (160, "Ground beef, pork, lamb; egg dishes"), (165, "All poultry; leftovers and casseroles"),
           (195, "Where tough cuts turn tender (about 195–205°F)"), (212, "Water boils (sea level)")]
    y_text = {0: 0, 40: 40, 90: 90, 140: 134, 145: 146.5, 160: 159, 165: 171.5, 195: 195, 212: 212}
    for f, t in pts:
        y = y_text[f]
        ax.plot([3.7, 4.0, 4.3], [f, y, y], color=INK, lw=1)
        ax.text(4.4, y, t, va="center", fontsize=10.5, weight="bold" if f in (145, 160, 165) else "normal")
        ax.text(2.4, y, f"{f}°F / {round((f - 32) / 1.8)}°C", va="center", ha="right", fontsize=10)
        ax.plot([2.45, 2.6], [y, f], color=INK, lw=1)
    save(fig, "temperature-ladder")


# 2. Fridge map ---------------------------------------------------------------------------------------
def fridge():
    fig, ax = blank(6.5, 4.6, (0, 13), (0, 9.4))
    ax.add_patch(FancyBboxPatch((0.3, 0.3), 6.4, 8.8, boxstyle="round,pad=0.05", fc="white", ec=INK, lw=2))
    shelves = [(7.2, 1.7, "TOP SHELF", "leftovers and ready-to-eat food", PALE), (5.4, 1.6, "MIDDLE SHELF", "dairy, eggs in their carton, tofu", PALE),
               (3.1, 2.1, "BOTTOM SHELF", "raw meat, poultry and fish,\non a rimmed tray", SAND), (0.55, 2.3, "DRAWERS", "vegetables | fruit", "white")]
    for y, h, t, s, c in shelves:
        ax.add_patch(Rectangle((0.5, y), 6.0, h, fc=c, ec=GRAY, lw=1.2, hatch="//" if c == SAND else None))
        ax.text(3.5, y + h / 2, f"{t}\n{s}", ha="center", va="center", fontsize=10.5, linespacing=1.4,
                bbox=dict(fc="white" if c == SAND else c, ec="none", pad=1.5))
    ax.add_patch(FancyBboxPatch((8.0, 0.3), 4.6, 8.8, boxstyle="round,pad=0.05", fc="white", ec=INK, lw=2))
    for y, h, t in [(6.4, 2.5, "DOOR\nthe warmest spot"), (3.6, 2.5, "mustard, soy sauce,\nother condiments"), (0.8, 2.5, "drinks and butter\n(no eggs, no raw meat)")]:
        ax.add_patch(Rectangle((8.3, y), 4.0, h, fc="white", ec=GRAY, lw=1.2))
        ax.text(10.3, y + h / 2, t, ha="center", va="center", fontsize=10.5, weight="bold" if "DOOR" in t else "normal")
    save(fig, "fridge-map")


# 3. Cooling curves -----------------------------------------------------------------------------------
def cooling():
    h, cp, ta = 10.0, 4186.0, 37.0                       # W/m2K, J/kgK, fridge air in F
    def tau(volume_l, area_m2):
        return volume_l * cp / (h * area_m2) / 3600
    pot = tau(5, 2 * math.pi * .12 ** 2 + math.pi * .24 * .11)
    dish = tau(5 / 3, 2 * .20 * .30 + 2 * (.20 + .30) * (5 / 3 / 1000 / .06))
    t = np.linspace(0, 12, 500)
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    ax.axhspan(40, 140, fc=SAND, alpha=.55, lw=0)
    ax.text(11.8, 134, "danger zone, 40–140°F", ha="right", va="top", fontsize=10)
    for k, c, ls, lab, at in [(pot, ORANGE, "-", "one deep pot, 5 L", 3.6), (dish, BLUE, "--", "three shallow dishes, 1⅔ L each", 1.55)]:
        y = ta + (140 - ta) * np.exp(-t / k)
        ax.plot(t, y, color=c, ls=ls, lw=2.5)
        hit = k * math.log((140 - ta) / (70 - ta))
        ax.plot(hit, 70, "o" if ls == "-" else "s", color=c, ms=7)
        print(f"   {lab}: tau {k:.2f} h, 70F at {hit:.2f} h, 41F at {k * math.log((140 - ta) / (41 - ta)):.1f} h")
    ax.text(4.1, 80, "one deep pot (5 L)", fontsize=10.5, weight="bold")
    ax.text(.15, 53, "three\nshallow\ndishes", fontsize=10.5, weight="bold", va="center")
    ax.axvline(2, color=INK, lw=1, ls=":"); ax.text(2.08, 128, "2 hours", fontsize=10)
    ax.axhline(70, color=INK, lw=1, ls=":"); ax.text(11.9, 72, "70°F", ha="right", fontsize=10)
    ax.set_xlim(0, 12); ax.set_ylim(35, 142); ax.set_xlabel("Hours in the refrigerator"); ax.set_ylabel("Food temperature (°F)")
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    save(fig, "cooling-curves")


# 4. Cut sizes ---------------------------------------------------------------------------
def cuts():
    fig, ax = blank(6.5, 2.9, (0, 6.5), (0, 2.9))
    items = [("Large dice", .75, .75, "¾ in (2 cm)"), ("Medium dice", .5, .5, "½ in (1.3 cm)"), ("Small dice", .25, .25, "¼ in (6 mm)"),
             ("Mince", .09, .09, "very fine"), ("Matchsticks", .125, 2.0, "⅛ × ⅛ × 2 in")]
    x = .35
    for name, w, h, note in items:
        cx = x + .55
        if name == "Matchsticks":
            for i in range(4):
                ax.add_patch(Rectangle((cx - .42 + i * .24, .65), w, h, fc=PALE, ec=INK, lw=1.2))
        elif name == "Mince":
            rng = np.random.default_rng(3)
            for _ in range(34):
                ax.add_patch(Rectangle((cx - .38 + rng.random() * .7, .72 + rng.random() * .55), w, h, angle=rng.random() * 90, fc=PALE, ec=INK, lw=.9))
        else:
            d = w * .35
            y0 = .7
            ax.add_patch(Rectangle((cx - w / 2, y0), w, h, fc=PALE, ec=INK, lw=1.2))
            ax.add_patch(Polygon([(cx - w / 2, y0 + h), (cx - w / 2 + d, y0 + h + d), (cx + w / 2 + d, y0 + h + d), (cx + w / 2, y0 + h)], fc="white", ec=INK, lw=1.2))
            ax.add_patch(Polygon([(cx + w / 2, y0), (cx + w / 2 + d, y0 + d), (cx + w / 2 + d, y0 + h + d), (cx + w / 2, y0 + h)], fc="#bfdbfe", ec=INK, lw=1.2))
        ax.text(cx, .42, name, ha="center", weight="bold", fontsize=10.5)
        ax.text(cx, .17, note, ha="center", fontsize=9.5)
        x += 1.2
    save(fig, "cut-sizes")


# 5. Onion dice ----------------------------------------------------------------------------------------
def onion():
    fig, axes = plt.subplots(1, 3, figsize=(6.5, 2.7))
    for i, ax in enumerate(axes):
        ax.set_xlim(-1.35, 1.35); ax.set_ylim(-.75, 1.35); ax.axis("off"); ax.set_aspect("equal")
        ax.plot([-1.3, 1.3], [0, 0], color=GRAY, lw=3)
        if i < 2:
            th = np.linspace(0, math.pi, 80)
            ax.fill(1.05 * np.cos(th), .95 * np.sin(th), fc=PALE, ec=INK, lw=1.5)
            ax.add_patch(Rectangle((-1.2, .1), .2, .22, fc=INK)); ax.text(-1.02, .5, "root", ha="right", fontsize=10)
    a = axes[0]
    for y in (.3, .58):
        a.plot([-.62, 1.05 * math.sqrt(max(0, 1 - (y / .95) ** 2))], [y, y], color=ORANGE, lw=2, ls="--")
    arrow(a, (1.32, .44), (1.02, .44), ORANGE)
    a.text(0, -.5, "1. Half an onion, flat side\ndown. A few level cuts,\nstopping short of the root.", ha="center", va="center", fontsize=9.8)
    b = axes[1]
    for x in np.linspace(-.45, .8, 6):
        b.plot([x, x], [.02, .95 * math.sqrt(1 - (x / 1.05) ** 2)], color=ORANGE, lw=2, ls="--")
    b.text(0, -.5, "3. Slice across, toward\nthe root. The dice\nfall off the end.", ha="center", va="center", fontsize=9.8)
    c = axes[2]
    # end-on view with lengthwise cuts
    c.clear(); c.set_xlim(-1.35, 1.35); c.set_ylim(-.75, 1.35); c.axis("off"); c.set_aspect("equal")
    c.plot([-1.3, 1.3], [0, 0], color=GRAY, lw=3)
    th = np.linspace(0, math.pi, 80)
    c.fill(np.cos(th), np.sin(th), fc=PALE, ec=INK, lw=1.5)
    for r in (.75, .5, .25): c.plot(r * np.cos(th), r * np.sin(th), color=GRAY, lw=1)
    for x in np.linspace(-.7, .7, 6): c.plot([x, x], [.02, math.sqrt(1 - x * x)], color=ORANGE, lw=2, ls="--")
    c.text(0, 1.18, "seen from the cut end", ha="center", fontsize=9.8)
    c.text(0, -.5, "2. Point the tip at the root\nand cut lengthwise,\nroot end still attached.", ha="center", va="center", fontsize=9.8)
    # put step 2 in the middle
    pb, pc = b.get_position(), c.get_position()
    b.set_position(pc); c.set_position(pb)
    save(fig, "onion-dice")


# 6. Heat transfer -------------------------------------------------------------------------------------
def heat():
    fig, axes = plt.subplots(1, 3, figsize=(6.5, 2.75))
    for ax in axes:
        ax.set_xlim(0, 10); ax.set_ylim(-3.6, 10); ax.axis("off"); ax.set_aspect("equal")
    a, b, c = axes
    a.add_patch(Rectangle((1, 2.6), 8, .7, fc=GRAY, ec=INK)); a.add_patch(FancyBboxPatch((2.6, 3.4), 4.8, 1.6, boxstyle="round,pad=0.1", fc=PALE, ec=INK, lw=1.5))
    for x in (3.2, 5, 6.8):
        arrow(a, (x, .5), (x, 2.4), ORANGE); arrow(a, (x, 3.45), (x, 4.6), ORANGE)
    a.text(5, 7.6, "CONDUCTION", ha="center", weight="bold"); a.text(5, -1.7, "hot metal touches\nthe food: searing", ha="center", va="center", fontsize=10)
    b.add_patch(Rectangle((1.5, 1.2), 7, 5.2, fc=PALE, ec=INK, lw=1.5)); b.add_patch(Ellipse((5, 3.7), 2.0, 1.3, fc="white", ec=INK, lw=1.5))
    for s in (1, -1):
        x = 5 + s * 1.0
        b.add_patch(FancyArrowPatch((x + s * .3, 1.7), (x + s * .3, 5.7), arrowstyle="-|>", mutation_scale=12, color=ORANGE, lw=1.6))
        b.add_patch(FancyArrowPatch((x + s * 1.9, 5.7), (x + s * 1.9, 1.7), arrowstyle="-|>", mutation_scale=12, color=ORANGE, lw=1.6))
    b.text(5, 7.6, "CONVECTION", ha="center", weight="bold"); b.text(5, -1.7, "moving water or air\ncarries it: boiling, baking", ha="center", va="center", fontsize=10)
    c.plot([1.2, 8.8], [6.3, 6.3], color=ORANGE, lw=5); c.add_patch(FancyBboxPatch((2.6, 1.6), 4.8, 1.4, boxstyle="round,pad=0.1", fc=PALE, ec=INK, lw=1.5))
    for x in (3, 5, 7):
        y = np.linspace(5.8, 3.9, 60); c.plot(x + .25 * np.sin(y * 7), y, color=ORANGE, lw=1.6); arrow(c, (x, 3.95), (x, 3.2), ORANGE)
    c.text(5, 7.6, "RADIATION", ha="center", weight="bold"); c.text(5, -1.7, "a glowing source beams\nit: broiler, grill coals", ha="center", va="center", fontsize=10)
    save(fig, "heat-transfer")


# 7. Thermometer placement -------------------------------------------------------------------------------
def probe():
    fig, axes = plt.subplots(1, 3, figsize=(6.5, 2.7))
    for ax in axes:
        ax.set_xlim(0, 10); ax.set_ylim(-3.4, 9); ax.axis("off"); ax.set_aspect("equal")
    def stick(ax, tip, tail):
        ax.plot([tip[0], tail[0]], [tip[1], tail[1]], color=INK, lw=2.5); ax.plot(*tip, "o", color=ORANGE, ms=8, mec=INK)
        ax.add_patch(Circle(tail, .75, fc="white", ec=INK, lw=1.8, zorder=5))
    a, b, c = axes
    a.add_patch(Ellipse((4.6, 3), 7.6, 3.6, fc=PALE, ec=INK, lw=1.5)); stick(a, (4.4, 3), (7.4, 7.4))
    a.text(5, -1.5, "Roast or thick chop:\ncenter of the thickest part", ha="center", va="center", fontsize=9.8)
    b.add_patch(FancyBboxPatch((.8, 2.2), 6.0, 1.3, boxstyle="round,pad=0.2", fc=PALE, ec=INK, lw=1.5)); stick(b, (3.8, 2.85), (9.0, 2.85))
    b.text(5, -1.5, "Burger, cutlet, thin chop:\nin from the side", ha="center", va="center", fontsize=9.8)
    c.add_patch(Ellipse((4.6, 3.1), 6.8, 4.4, fc=PALE, ec=INK, lw=1.5)); c.plot([1.6, 7.4], [2.3, 2.3], color="white", lw=13, solid_capstyle="round");
    c.text(4.5, 2.25, "bone", ha="center", va="center", fontsize=9.5); stick(c, (4.8, 4.0), (7.6, 7.6))
    c.text(5, -1.5, "Thigh or whole bird:\nthick meat, off the bone", ha="center", va="center", fontsize=9.8)
    save(fig, "thermometer-placement")


# 8. Three salts ------------------------------------------------------------------------------------------
def salts():
    fig, ax = plt.subplots(figsize=(6.5, 2.2))
    names = ["Fine table or sea salt", "Morton kosher", "Diamond Crystal kosher"]
    per = [6.0, 16 / 3, 8 / 3]
    for i, (n, g) in enumerate(zip(names, per)):
        v = 6 / g
        ax.barh(2 - i, v, height=.55, fc=[PALE, "white", SAND][i], ec=INK, hatch=[None, "..", "///"][i], lw=1.4)
        ax.text(v + .05, 2 - i, ["1 tsp", "1⅛ tsp (a bit over 1)", "2¼ tsp"][i], va="center")
    ax.set_yticks([2, 1, 0], names); ax.set_xlim(0, 3.1); ax.set_xlabel("Teaspoons needed for 6 g of salt")
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    save(fig, "three-salts")


# 9. Baker's percentages ------------------------------------------------------------------------------------
def bakers():
    fig, ax = plt.subplots(figsize=(6.5, 3.1))
    rows = [("Sandwich loaf", 62), ("Pizza, home oven", 65), ("Rustic loaf", 72), ("Pan focaccia (Recipe 19)", 75), ("Ciabatta-style", 80)]
    for i, (n, w) in enumerate(rows):
        y = len(rows) - i
        me = "Recipe" in n
        ax.barh(y, w, height=.6, fc=ORANGE if me else PALE, ec=INK, hatch="///" if me else None, lw=1.3)
        ax.text(w + 1, y, f"about {w}%" if not me else "75%", va="center", weight="bold" if me else "normal")
    ax.set_yticks(range(len(rows), 0, -1), [r[0] for r in rows]); ax.set_xlim(0, 100)
    ax.set_xlabel("Water as a percentage of flour weight (stiffer dough on the left, wetter on the right)")
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    save(fig, "bakers-percentages")


# 10. Hands-on minutes ---------------------------------------------------------------------------------------
def effort():
    mins = menu_to_list.run()[-1]
    fig, axes = plt.subplots(1, 4, figsize=(6.5, 2.4), sharey=True)
    for w, ax in enumerate(axes):
        v = [mins[w * 7 + d] for d in range(7)]
        ax.bar(range(7), v, fc=[ORANGE if d in (0, 6) else PALE for d in range(7)], ec=INK, lw=1)
        for d in (0, 6): ax.patches[d].set_hatch("///")
        ax.set_xticks(range(7), list("SMTWTFS")); ax.set_title(f"Week {w + 1}: {sum(v)} min", fontsize=10.5)
        for d, x in enumerate(v):
            ax.text(d, x + 2, x or "0", ha="center", fontsize=9)
        for s in ("top", "right"): ax.spines[s].set_visible(False)
    axes[0].set_ylabel("Hands-on minutes"); axes[0].set_ylim(0, 108)
    save(fig, "effort-by-day")


# 11. Party timeline -------------------------------------------------------------------------------------------
def party():
    plan = timeline.schedule()
    order = sorted(plan, key=lambda n: plan[n])
    fig, ax = plt.subplots(figsize=(6.5, 5.0))
    style = {"hands": (ORANGE, "///", "hands-on"), "oven": (BLUE, None, "in the oven"), "burner": (PALE, "...", "on a burner"), "wait": ("white", None, "just waiting")}
    seen = set()
    for i, n in enumerate(order):
        s, e = plan[n]
        k = timeline.TASKS[n][3].split(":")[0]
        c, h, lab = style[k]
        ax.barh(i, (e - s) / 60, left=s / 60, height=.68, fc=c, ec=INK, hatch=h, lw=1.1, label=lab if k not in seen else None)
        seen.add(k)
    ax.set_yticks(range(len(order)), [n.replace(", refrigerate", "") for n in order], fontsize=9.6); ax.invert_yaxis()
    ax.axvline(19, color=INK, lw=2); ax.text(18.95, -1.1, "dinner 7:00", ha="right", fontsize=10, weight="bold")
    ax.set_xticks(range(13, 21), ["1 pm", "2", "3", "4", "5", "6", "7", "8 pm"]); ax.set_xlim(13, 20); ax.set_ylim(len(order) - .4, -1.6)
    ax.grid(axis="x", color="#e2e8f0"); ax.set_axisbelow(True)
    ax.legend(loc="lower left", fontsize=9.6, frameon=True, edgecolor=GRAY)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    save(fig, "party-timeline")


for f in (ladder, fridge, cooling, cuts, onion, heat, probe, salts, bakers, effort, party):
    f()
