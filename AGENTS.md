# The "Pro Enough" Guide to Cooking & Menu Planning: notes for AI agents

This repo is one free guide in the Pro Enough series by Sam Posten (ProEnough LLC), licensed CC BY-SA 4.0. It's public and open to pull requests. These notes are for any AI agent working on it, whether a contributor's or the maintainer's.

## The one file you edit

`pro-enough-cooking-guide.md` is the source. The `.html` and `.pdf` are generated from it after a merge: **never edit or commit them by hand.** Don't touch `README.md`, `LICENSE` or `.github/` either.

If the repo has `figures/make_figures.py`, figures are generated too. A figure fix changes only that script, never the image files.

## Generated blocks: read this before touching a recipe

Everything between `<!-- BEGIN ... -->` and `<!-- END -->` in the guide is written by a script: the recipes, menus, shopping lists, the scaled example, the audit and the party timeline. **Don't edit those blocks by hand.** Change the data instead:

- `code/recipes.json` and `code/ingredients.json`: recipes, weights, densities, packages, allergens. Then run `python3 code/check_recipes.py`, which checks that weights and volumes agree.
- `code/menu.json`: the four weeks. Then run `python3 code/menu_to_list.py`, which audits portions, storage days and shopping.
- `code/timeline.py`: the dinner party.
- Finally run `python3 code/update_guide.py` to refill the guide, and `python3 code/update_guide.py --check` to confirm it matches.

A PR that fixes a recipe edits the JSON **and** includes the refreshed blocks in the guide. If a change alters `effort-by-day` or `party-timeline`, update `figures/make_figures.py` too.

**Food safety is the top priority.** Every temperature, time and storage figure follows USDA, FDA, CDC or foodsafety.gov. If a number changes, change it in Sections 4 and 5, the recipes, the figures and the cheat sheet together.

**Recipes are untested until someone cooks them.** Don't write that a recipe was tested or tasted unless a person really did it.

## Sending a fix

- **One fix per PR,** on its own branch from the latest `main`, for example `fix/s12-boil-time`. Title it `§N: <what changed>`.
- **Every factual change needs a source:** link the official page and point to the specific line. Prefer primary sources (standards bodies, official docs, specs, government agencies) over blogs and forums. No source, no PR.
- In the PR body, say what was wrong (quote it), what it says now, the source, and the category: safety, fact, outdated, consistency, structure or clarity.
- **Fix every occurrence:** if a number also appears in the cheat sheet (Appendix A) or another section, fix them all in the same PR. A new term goes in the glossary (Appendix B).
- **Keep the voice and format:** friendly, plain English, no emoji. Keep the existing Markdown: callouts like `> [!NOTE]`, `> **Try It Yourself (N mins):**` boxes, tables, `### N.` section numbering. Write a literal dollar sign in prose as `\$`, because the build treats `$...$` as math.
- **Out of scope for PRs:** style rewrites, reorganizing, new topics, trimming for length, matters of taste. Open an issue (Suggestion) for those instead.
- Use placeholder data only (`example.com`, documentation IP ranges, obviously fake keys). Original words only: paraphrase, don't paste.

## Maintainer only (Sam's Mac)

- Merge only with Sam's OK. For a batch of review PRs, Sam's rule is: verify each claim against its source, merge the ones that hold up, comment on the rest, and send Sam only the disagreements.
- After merging: if a figure changed, first run `uv run --no-project --with numpy --with matplotlib --with scipy --with sympy --with schemdraw --with pandas --with statsmodels python figures/make_figures.py`. Then rebuild with `~/Claude/pe-guides-kit/.venv/bin/python ~/Claude/pe-guides-kit/build_guide.py pro-enough-cooking-guide.md` (it needs an unsandboxed shell, since it runs headless Chromium). Then commit the `.html` and `.pdf`, push, and run `make_pe_page.py` and push `proenough-site`, so proenough.com/guides serves the new PDF. Pushing `proenough-site` publishes, so do it only as part of a release Sam asked for.
- Word-count targets are guidance; up to about 25% over is fine.
