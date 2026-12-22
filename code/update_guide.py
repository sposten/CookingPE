"""Fill (or check) the generated blocks in the guide: recipes, menus, shopping lists, audit, timeline.

python3 update_guide.py            rewrite the blocks from recipes.json, menu.json and timeline.py
python3 update_guide.py --check    exit 1 if the guide and the data disagree
"""
import re, subprocess, sys
from pe_kitchen import HERE, RECIPES, allergens
from scale_recipe import table
import menu_to_list as m

GUIDE = HERE.parent / "pro-enough-cooking-guide.md"


def script(name, *args):
    return subprocess.run([sys.executable, str(HERE / name), *args], capture_output=True, text=True, check=True).stdout.strip()


def recipe(rid):
    r = RECIPES[rid]
    found = ", ".join(allergens(r)) or "none of the US nine"
    steps = "\n".join(f"{i}. {s}" for i, s in enumerate(r["steps"], 1))
    return (f"#### Recipe {r['n']}: {r['title']}\n\n"
            f"**Makes:** {r['makes']} · **Hands-on:** {r['hands_on']} min · **Total:** {r['total']} · **Allergens:** {found}\n\n"
            f"{table(r)}\n\n{steps}\n\n"
            f"**Done when:** {r['done']}\n\n**Store:** {r['storage']}\n\n**Change it up:** {r['variations']}")


def block(kind, *args):
    if kind == "recipe":
        return recipe(args[0])
    if kind == "scale":
        return table(RECIPES[args[0]], float(args[1]))
    if kind == "audit":
        return "```text\n$ python3 menu_to_list.py\n" + script("menu_to_list.py") + "\n```"
    if kind == "timeline":
        return script("timeline.py")
    if kind == "menu":
        return m.menu_table(m.MENU["weeks"][int(args[0]) - 1])
    if kind == "shop":
        rows = next(v for (w, t), v in m.run()[1].items() if w == int(args[0]) and t.startswith(args[1]))
        return m.list_table(rows)
    raise SystemExit(f"unknown block {kind}")


text = GUIDE.read_text()
new = re.sub(r"<!-- BEGIN ([^>]*?) -->.*?<!-- END -->",
             lambda x: f"<!-- BEGIN {x[1]} -->\n\n{block(*x[1].split())}\n\n<!-- END -->", text, flags=re.S)
if "--check" in sys.argv:
    print("Guide matches the data." if new == text else "Guide and data disagree: run update_guide.py")
    sys.exit(new != text)
GUIDE.write_text(new)
print("Updated", GUIDE.name)
