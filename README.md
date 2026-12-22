# CookingPE — The "Pro Enough" Guide to Cooking & Menu Planning

A friendly, practical, zero-gatekeeping guide to feeding yourself and a few other people well: safe food, how cooking works, twenty master recipes by weight and volume, and four weeks of menus with shopping lists, ending in a dinner party for six.

> **Recipe status:** the recipes are built from standard ratios and official safe temperatures, and a script checks their weights and volumes. They have not been through a test kitchen yet. If you cook one, please [tell us how it went](../../issues/new/choose).

## Files in This Repository

- **[`pro-enough-cooking-guide.md`](pro-enough-cooking-guide.md)** — Full Markdown source (with Mermaid diagrams, tables, and exercises).
- **[`pro-enough-cooking-guide.html`](pro-enough-cooking-guide.html)** — Standalone, offline, print-ready HTML handout.
- **[`pro-enough-cooking-guide.pdf`](pro-enough-cooking-guide.pdf)** — Ready-to-share PDF version.
- **[`code/`](code/)** — The recipes and menus as data, plus small Python scripts (standard library only) that scale recipes, build shopping lists, audit the menus and time a dinner.
- **[`figures/`](figures/)** — SVG figures and `make_figures.py`, the script that regenerates them.

## What's Inside

1. **Part 1: Before You Turn On the Stove** — Why cook (and a 90-second history), a kitchen on a budget, knives, food safety (temperatures, time, cooling, storage, thawing, reheating), fire, burns and cuts, allergens, reading a recipe, and measuring by grams and cups.
2. **Part 2: How Cooking Works** — Heat and browning; salt, fat, acid and heat-style; stovetop, oven, grill and air fryer; simmering, steaming, braising and pressure; sauces, stocks and soups; spices across cuisines; baking and baker's percentages.
3. **Part 3: What You're Cooking** — Eggs; rice, grains and pasta; beans, lentils and tofu; vegetables; chicken, beef and pork; fish and shellfish.
4. **Part 4: Twenty Master Recipes** — From a pot of rice to braised beef, each with weights and US measures, allergens, "done when," storage and variations.
5. **Part 5: Planning, So It Actually Happens** — Menu templates and effort levels, shopping lists and unit prices, the freezer and leftovers, nutrition in general terms, cooking for one, a family or shift work, scaling, and timing several dishes.
6. **Part 6: Four Weeks, One Dinner Party, and a Playbook** — Alex and Priya's four weekly menus with generated shopping lists, a dinner party for six with a backward timeline, and "Dinner is going wrong, now what?"
7. **Appendix A:** The "Pro Enough" Cooking & Menu Planning Cheat Sheet.
8. **Appendix B:** A–Z Glossary.
9. **Appendix C:** Where to Learn More.

## Try the Scripts

```bash
cd code
python3 scale_recipe.py chili 0.5      # scale a recipe
python3 scale_recipe.py rice --serves 6
python3 menu_to_list.py --week 1       # a week's menu and shopping list
python3 timeline.py --dinner 18:30     # the party, timed for 6:30
```

## Build

```bash
python3 code/update_guide.py           # refill recipes, menus and lists from the data
uv run --no-project --with numpy --with matplotlib python figures/make_figures.py
~/Claude/pe-guides-kit/.venv/bin/python ~/Claude/pe-guides-kit/build_guide.py pro-enough-cooking-guide.md
```

## Read It Online

The latest edition of every guide in the series is at **[proenough.com/guides](https://proenough.com/guides/)**.

## Suggest a Change

Corrections and improvements are welcome. [Open an issue](../../issues/new/choose) to flag a mistake, or send a pull request that edits `pro-enough-cooking-guide.md` (the HTML and PDF are rebuilt after merging). Recipes, menus and shopping lists are generated from `code/*.json`, so fix those there. See [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`AGENTS.md`](AGENTS.md) for the details.

## License

© 2026 Sam Posten, ProEnough LLC. Licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (see [`LICENSE`](LICENSE)). You're free to read, print, share, and adapt it, including for classes and workshops, as long as you credit "Sam Posten, ProEnough LLC (proenough.com)" and share adapted versions under the same license.
