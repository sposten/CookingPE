"""Check that every weight agrees with its US volume. Exits 1 if any is off by more than 6%."""
import sys
from pe_kitchen import ING, RECIPES, grams_from_volume, allergens

bad = lines = 0
for r in RECIPES.values():
    for key, g, qty, unit, note in r["ingredients"]:
        lines += 1
        want = grams_from_volume(key, qty, unit)
        if want is None:
            print("NO DENSITY", r["id"], key); bad += 1
        elif abs(want - g) > max(0.06 * g, 0.3):
            print(f"MISMATCH {r['id']}: {key} {g} g vs {qty} {unit} = {want:.1f} g"); bad += 1
print(f"{len(RECIPES)} recipes, {lines} ingredient lines, {bad} problems")
d = RECIPES["focaccia"]["ingredients"]
flour = next(g for k, g, *_ in d if k == "flour")
for k in ("water", "salt", "yeast", "olive_oil"):
    g = next(g for kk, g, *_ in d if kk == k)          # first line of each is the dough's share
    print(f"  focaccia dough {k}: {g / flour:.1%}")
sys.exit(bool(bad))
