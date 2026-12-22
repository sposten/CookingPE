"""Shared helpers for the CookingPE scripts. Standard library only."""
import json, math
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ING = {k: v for k, v in json.loads((HERE / "ingredients.json").read_text()).items() if not k.startswith("_")}
RECIPES = {r["id"]: r for r in json.loads((HERE / "recipes.json").read_text())}
TSP = {"tsp": 1, "tbsp": 3, "cup": 48}
GRAMS = {"oz": 28.35, "lb": 453.6}
GLYPH = {Fraction(1, 8): "⅛", Fraction(1, 4): "¼", Fraction(1, 3): "⅓", Fraction(1, 2): "½",
         Fraction(2, 3): "⅔", Fraction(3, 4): "¾"}
ORDER = ["egg", "milk", "wheat", "soy", "sesame", "fish", "peanut", "tree nut", "shellfish"]


def grams_from_volume(key, qty, unit):
    """What the US amount should weigh, or None if it can't be worked out."""
    item = ING[key]
    if unit in GRAMS:
        return qty * GRAMS[unit]
    if unit == "each":
        return qty * item["g_each"]
    per_tsp = item.get("g_per_tsp") or (item["g_per_cup"] / 48 if "g_per_cup" in item else None)
    return qty * TSP[unit] * per_tsp if per_tsp else None


def nice(qty):
    """1.5 -> 1½, using only fractions a measuring set has. Rounds to the nearest one."""
    whole = math.floor(qty)
    part = min([Fraction(0), *GLYPH, Fraction(1)], key=lambda f: abs(float(f) - (qty - whole)))
    if part == 1:
        whole, part = whole + 1, Fraction(0)
    return (str(whole) if whole or not part else "") + (GLYPH[part] if part else "")


def us(key, qty, unit):
    """Readable US amount. Moves to a bigger or smaller spoon when scaling makes the number silly."""
    if unit in TSP:
        t = qty * TSP[unit]
        unit = "cup" if t >= 11.99 else "tbsp" if t >= 2.99 else "tsp"
        qty = t / TSP[unit]
        text = nice(qty)
        base = math.floor(qty * 4 + 1e-6) / 4
        extra = (qty - base) * 16
        if unit == "cup" and base and extra > 0.9 and abs(math.modf(qty * 3 + 1e-3)[0]) > 0.01:
            return f"{nice(base)} cup{'s' if base > 1 else ''} + {nice(extra)} tbsp"
        return f"{text} {unit}{'s' if unit == 'cup' and qty > 1 else ''}" if text != "0" else "a pinch"
    if unit in GRAMS:
        return f"{nice(qty)} {unit}"
    word = ING[key].get("each_name", "")
    if word and qty > 1:
        word = {"leaf": "leaves"}.get(word, word + "s")
    if "can" in word:
        return f"{nice(qty)} × {word}"
    if not word and key in ("onion", "carrot", "bell_pepper", "apple"):
        return f"{nice(qty)} medium" if key != "bell_pepper" else nice(qty)
    if key == "shallot":
        return f"{nice(qty)} small"
    if key == "egg":
        return nice(qty)
    return f"{nice(qty)} {word}".strip()


def grams(g):
    """Rounded weight. Uses a no-break space so the unit stays with its number."""
    if g < 1:
        return "under 1\u00a0g"
    if g < 10:
        text = f"{g:.1f}".rstrip("0").rstrip(".")
    elif g < 100 or g == int(g):
        text = f"{g:,.0f}"
    else:
        text = f"{5 * round(g / 5):,}"
    return text + "\u00a0g"


def allergens(recipe):
    found = {a for key, *_ in recipe["ingredients"] for a in ING[key].get("allergens", [])}
    return [a for a in ORDER if a in found]
