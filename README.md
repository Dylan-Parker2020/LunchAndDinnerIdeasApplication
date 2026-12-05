# Lunch and Dinner Picker

A small web app that answers the question "what's for lunch or dinner?" It picks a recipe for you at random, or finds recipes that use the ingredients you already have. Each recipe comes with its ingredient list and step-by-step instructions.

The app is plain HTML, CSS and JavaScript. It needs no server, build step or install. Open `index.html` in a browser and it works.

## Features

- **Surprise me:** shows a random recipe. You can limit it to lunch, dinner or any meal.
- **Search by ingredients:** type what's in your fridge (chicken, rice, spinach...) and see recipes that use those ingredients, with your matches highlighted. You can show recipes that use any of your ingredients or only those that use all of them.
- **Saved:** save the recipes you like so you can find them again.
- **All recipes:** browse the whole collection, filter by name and sort A to Z, by quickest cooking time or by fewest ingredients.
- **Recently shown:** jump back to the last few recipes you looked at.
- **Over 600 recipes:** stir-fries, tacos, pastas, soups, wraps, classics and more. Each one lists its cooking time and number of servings.

Your saved and recent recipes are stored in your browser's local storage, so they stay on your device and are never uploaded anywhere.

## Getting started

```bash
git clone https://github.com/Dylan-Parker2020/LunchAndDinnerIdeasApplication.git
cd LunchAndDinnerIdeasApplication
open index.html        # macOS. On Windows use: start index.html
```

You can also double-click `index.html`.

### Host it on GitHub Pages

1. Go to the repository's **Settings → Pages**.
2. Under **Build and deployment**, pick **Deploy from a branch**, then choose `main` and `/ (root)`.
3. Save. After a minute the app is live at `https://dylan-parker2020.github.io/LunchAndDinnerIdeasApplication/`.

## Project structure

| File | What it does |
| --- | --- |
| `index.html` | The page layout and the security policy. |
| `styles.css` | All styling. |
| `app.js` | App logic and the hand-written core recipes. |
| `recipes.js` | Extra recipes that load into the app as `window.MORE`. This file is generated, so don't edit it by hand. |
| `build_recipes.py` | The Python script that generates `recipes.js`. |

## Security

- A strict Content-Security-Policy only allows scripts and styles from the site itself, plus Google Fonts. No inline scripts or styles are used, so injected code can't run.
- Everything placed into the page is HTML-escaped, including search terms and recipe text.
- Data read back from local storage is validated (recipe IDs must be real, search terms are strings with limited length and count), so tampered or corrupted storage can't break the page or inject markup.
- The app has no server, no accounts, no forms and no network requests apart from loading fonts. Saved data never leaves the browser.

## Adding or changing recipes

`build_recipes.py` builds recipe "families" (stir-fries, tacos, pastas...). Each family pairs a cooking style with proteins that suit it, so every recipe gets its own ingredient list and steps. Recipes that already exist in `index.html` are skipped by name.

To rebuild after you change the script (Python 3, no extra packages):

```bash
python3 build_recipes.py
```

It rewrites `recipes.js` and prints how many recipes it generated.

Each recipe entry has this format:

```
[name, meal, minutes, serves, blurb, ingredients, steps]
```

- `meal` holds one or more of `L` (lunch), `D` (dinner) and `B` (breakfast), for example `"LD"`
- `minutes` is the total cooking time
- `serves` is the number of servings
- `ingredients` and `steps` are lists of strings

To add a one-off recipe, add an entry to the `CLASSIC` list near the bottom of `build_recipes.py`, then run the script again. Recipes hand-written in `app.js` are skipped by name.
