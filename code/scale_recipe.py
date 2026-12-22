"""Scale a recipe.   python3 scale_recipe.py chili 0.5     or     python3 scale_recipe.py rice --serves 6"""
import sys
from pe_kitchen import RECIPES, ING, us, grams


def table(recipe, factor=1.0):
    rows = ["| Ingredient | Weight | US measure |", "| :--- | ---: | :--- |"]
    for key, g, qty, unit, note in recipe["ingredients"]:
        name = ING[key]["name"]
        if note.startswith("drained"):
            name = name.removesuffix(", drained")
        name += (f", {note}" if note else "")
        rows.append(f"| {name[0].upper() + name[1:]} | {grams(g * factor)} | {us(key, qty * factor, unit)} |")
    return "\n".join(rows)


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in RECIPES:
        sys.exit("usage: scale_recipe.py RECIPE FACTOR | --serves N\nrecipes: " + ", ".join(RECIPES))
    r = RECIPES[sys.argv[1]]
    f = float(sys.argv[3]) / r["serves"] if sys.argv[2] == "--serves" else float(sys.argv[2])
    print(f"{r['title']} x {f:g} = {r['serves'] * f:g} servings\n")
    print(table(r, f))
