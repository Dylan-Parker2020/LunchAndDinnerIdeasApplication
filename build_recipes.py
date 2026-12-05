#!/usr/bin/env python3
"""Builds recipes.js: extra recipes for the Lunch and Dinner Picker.

Each family (stir-fries, tacos, pastas...) pairs a style with proteins that suit it,
so every recipe has its own ingredient list and steps. Run: python3 build_recipes.py
Recipes already hand-written in index.html are skipped by name.
"""
import json, re, pathlib

HERE = pathlib.Path(__file__).parent
OUT = []
EXISTING = set(re.findall(r'^\["([^"]+)"', (HERE / "index.html").read_text(), re.M))
SEEN = set(EXISTING)

PROPER = {"Dijon", "Cajun", "Italian", "Greek", "Swiss", "Caesar", "Monterey", "Jack", "Mexican",
          "Worcestershire", "BBQ", "Gruyere", "Yukon", "Gold", "Parmesan", "Brussels", "Thai"}


def short(s):
    """'3 tbsp soy sauce' -> 'soy sauce'."""
    s = s.split(",")[0]
    s = re.sub(r"\(.*?\)", "", s)
    for _ in range(3):
        s = re.sub(r"^\s*[\d/½¼¾.]+\s*", "", s)
        s = re.sub(r"^(lbs?|oz|cups?|tbsp|tsp|cloves?|cans?|heads?|bunch|jar|bag|box|pinch of|sprigs?|"
                   r"slices?|stalks?|sheets?|ears?|packs?|large|small|medium|whole|boneless|bone-in)\s+",
                   "", s, flags=re.I)
    s = s.replace(" for serving", "").replace(" for topping", "").strip()
    if s.lower() in ("lime", "limes", "lemon", "lemons"):
        return s.lower().rstrip("s") + " juice"
    w = s.split(" ")
    if w and w[0] not in PROPER and not w[0].isupper():
        w[0] = w[0].lower()
    return " ".join(w)


def join(items):
    items = [i for i in items if i]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def add(name, meal, t, s, blurb, ing, steps):
    if name in SEEN:
        return
    SEEN.add(name)
    # drop repeated ingredient lines, keep order
    seen, ings = set(), []
    for i in ing:
        if i not in seen:
            seen.add(i)
            ings.append(i)
    OUT.append([name, meal, t, s, blurb, ings, steps])


# ---------- shared proteins ----------
BITE = {  # cut small and cooked in a skillet
    "chicken": ("Chicken", "chicken", "1 1/2 lb boneless chicken breast or thighs, cut in bite-size pieces",
                "Cook the chicken in 1 tbsp oil over medium-high heat 6 to 7 minutes until browned and cooked through"),
    "beef": ("Beef", "beef", "1 lb flank steak, sliced thin against the grain",
             "Sear the beef in 1 tbsp oil over high heat in two batches, 2 to 3 minutes each, until browned"),
    "shrimp": ("Shrimp", "shrimp", "1 lb shrimp, peeled and deveined",
               "Cook the shrimp in 1 tbsp oil over medium-high heat 1 to 2 minutes a side until pink"),
    "pork": ("Pork", "pork", "1 lb pork tenderloin, sliced thin",
             "Cook the pork in 1 tbsp oil over medium-high heat 4 to 5 minutes until browned and cooked through"),
    "tofu": ("Tofu", "tofu", "14 oz extra-firm tofu, pressed and cut in cubes",
             "Fry the tofu in 2 tbsp oil over medium-high heat 8 to 10 minutes, turning, until golden on all sides"),
    "chickpea": ("Chickpea", "chickpeas", "2 cans (15 oz) chickpeas, drained and patted dry",
                 "Toast the chickpeas in 1 tbsp oil with a pinch of salt 6 to 8 minutes until lightly crisp"),
}
WHOLE = {  # cooked whole then sliced, for bowls and salads
    "chicken": ("Chicken", "chicken", "1 1/2 lb boneless chicken breasts",
                "Season the chicken with salt and pepper and cook in 1 tbsp oil over medium-high heat 6 to 7 minutes a side until 165°F inside; rest 5 minutes and slice"),
    "salmon": ("Salmon", "salmon", "4 salmon fillets (about 1 1/2 lb)",
               "Season the salmon and cook skin-side up in 1 tbsp oil 4 minutes, then flip and cook 3 to 4 minutes more until it flakes"),
    "shrimp": ("Shrimp", "shrimp", "1 1/2 lb shrimp, peeled and deveined",
               "Season the shrimp and cook in 1 tbsp oil 1 to 2 minutes a side until pink"),
    "tofu": ("Tofu", "tofu", "14 oz extra-firm tofu, pressed and cut in cubes",
             "Fry the tofu in 2 tbsp oil 8 to 10 minutes, turning, until golden; season with salt"),
    "steak": ("Steak", "steak", "1 1/2 lb sirloin or flank steak",
              "Season the steak well and sear in a very hot oiled skillet 4 to 5 minutes a side for medium; rest 5 minutes and slice thin"),
    "chickpea": BITE["chickpea"],
}

# ---------- A. stir-fries ----------
STIR = [
    ("Garlic Ginger", ["3 tbsp soy sauce", "1 tbsp honey", "4 cloves garlic, minced", "1 tbsp fresh ginger, grated", "1 tsp cornstarch"],
     ["2 cups snap peas", "1 carrot, sliced"], "Bright with fresh ginger and plenty of garlic."),
    ("Teriyaki", ["1/2 cup teriyaki sauce", "1 tsp cornstarch"], ["2 cups broccoli florets", "1 red bell pepper, sliced"],
     "A sticky-sweet glaze that clings to every piece."),
    ("Sweet Chili", ["1/3 cup sweet chili sauce", "1 tbsp soy sauce", "1 lime"], ["1 red bell pepper, sliced", "2 cups snap peas"],
     "Sweet heat with a squeeze of lime."),
    ("Black Pepper", ["2 tbsp soy sauce", "2 tbsp oyster sauce", "1 tsp coarsely ground black pepper", "1 tsp sugar"],
     ["1 onion, sliced", "1 green bell pepper, sliced"], "Savoury and peppery, like the takeout classic."),
    ("Honey Sesame", ["3 tbsp honey", "3 tbsp soy sauce", "1 tsp sesame oil", "1 tsp cornstarch", "1 tbsp sesame seeds"],
     ["2 cups broccoli florets", "1 carrot, sliced"], "Glossy honey sauce finished with toasted sesame."),
    ("Peanut", ["3 tbsp peanut butter", "3 tbsp soy sauce", "1 tbsp honey", "1 lime", "1 tsp sriracha"],
     ["1 red bell pepper, sliced", "2 cups shredded cabbage", "1/4 cup peanuts, chopped"], "Creamy, nutty and a little spicy."),
    ("Szechuan", ["3 tbsp soy sauce", "1 tbsp rice vinegar", "1 tbsp chili garlic sauce", "1 tsp sugar", "4 dried red chiles"],
     ["1 zucchini, sliced", "1 red bell pepper, diced"], "Fiery, tangy and fast."),
    ("Hoisin", ["1/4 cup hoisin sauce", "2 tbsp soy sauce", "1 tbsp rice vinegar"],
     ["3 heads baby bok choy, halved", "8 oz mushrooms, sliced"], "Rich hoisin with tender bok choy and mushrooms."),
]
for sname, sauce, veg, blurb in STIR:
    for key in ["chicken", "beef", "shrimp", "pork", "tofu"]:
        P, p, ping, cook = BITE[key]
        garlic = [] if "garlic" in " ".join(sauce) else ["2 cloves garlic, minced"]
        sauce_core = [x for x in sauce if "peanuts" not in x and "sesame seeds" not in x]
        finish = "Sprinkle with sesame seeds and green onions" if "sesame seeds" in " ".join(sauce) else "Top with green onions"
        add(f"{sname} {P} Stir-Fry", "D", 25, 4, blurb,
            [ping] + veg + sauce + garlic + ["2 tbsp vegetable oil", "3 green onions, sliced", "Cooked rice for serving"],
            [f"Whisk the {join([short(x) for x in sauce_core])} with 2 tbsp water to make the sauce.",
             f"{cook}; move to a plate.",
             f"Add the remaining oil{' and garlic' if garlic else ''}, then stir-fry the {join([short(x) for x in veg if 'peanut' not in x])} 3 to 4 minutes until crisp-tender.",
             f"Return the {p} to the pan, pour in the sauce and toss 1 to 2 minutes until glossy and coated.",
             f"{finish}{', plus the peanuts,' if 'peanut' in ' '.join(veg) else ''} and serve over rice."])

# ---------- B. noodles ----------
NOODLE = [
    ("{P} Lo Mein", "Soft noodles tossed with vegetables in a savoury sauce.",
     ["12 oz lo mein noodles or spaghetti", "3 tbsp soy sauce", "1 tbsp oyster sauce", "1 tsp sugar", "1 tsp sesame oil",
      "2 cups shredded cabbage", "1 carrot, cut in matchsticks", "4 oz mushrooms, sliced", "2 cloves garlic, minced", "3 green onions, sliced"],
     ["Cook the noodles according to the package, drain and toss with the sesame oil.",
      "Stir together the soy sauce, oyster sauce and sugar.",
      "{cook}; set aside.",
      "Stir-fry the cabbage, carrot, mushrooms and garlic in 1 tbsp oil 3 to 4 minutes.",
      "Add the noodles, {p} and sauce and toss over high heat 2 minutes. Top with green onions."]),
    ("Spicy Basil {P} Noodles", "Wide rice noodles with chiles and a fistful of basil.",
     ["12 oz wide rice noodles", "3 tbsp soy sauce", "1 tbsp oyster sauce", "1 tbsp fish sauce", "1 tbsp brown sugar",
      "1 tbsp chili garlic sauce", "1 red bell pepper, sliced", "1 onion, sliced", "3 cloves garlic, minced", "1 cup fresh basil leaves"],
     ["Soak or boil the noodles according to the package; drain.",
      "Mix the soy sauce, oyster sauce, fish sauce, brown sugar and chili garlic sauce.",
      "{cook}; set aside.",
      "Stir-fry the onion, pepper and garlic in 1 tbsp oil 3 minutes.",
      "Add the noodles, {p} and sauce; toss 2 minutes, then fold in the basil until just wilted."]),
    ("Garlic Butter {P} Noodles", "Buttery, garlicky noodles that disappear fast.",
     ["12 oz spaghetti or egg noodles", "4 tbsp butter", "6 cloves garlic, minced", "2 tbsp soy sauce", "1 tbsp oyster sauce",
      "1 tbsp brown sugar", "2 cups broccoli florets", "1/4 cup grated parmesan", "3 green onions, sliced"],
     ["Cook the noodles, adding the broccoli for the last 3 minutes; drain, saving 1/2 cup water.",
      "{cook}; set aside.",
      "Melt the butter in the same pan and cook the garlic over low heat 2 minutes until fragrant.",
      "Stir in soy sauce, oyster sauce and brown sugar, then add the noodles, broccoli and {p}.",
      "Toss with parmesan and splashes of noodle water until glossy; top with green onions."]),
    ("{P} Yakisoba", "Japanese-style fried noodles with a tangy sauce.",
     ["3 packs (6 oz) yakisoba or ramen noodles", "3 tbsp Worcestershire sauce", "2 tbsp soy sauce", "1 tbsp ketchup", "1 tbsp sugar",
      "3 cups shredded cabbage", "1 carrot, cut in matchsticks", "1 onion, sliced"],
     ["Loosen the noodles in hot water and drain.",
      "Whisk the Worcestershire, soy sauce, ketchup and sugar.",
      "{cook}; set aside.",
      "Stir-fry the onion, cabbage and carrot in 1 tbsp oil 4 minutes.",
      "Add the noodles, {p} and sauce and toss over high heat 2 to 3 minutes until lightly charred."]),
    ("Peanut {P} Noodles", "Saucy peanut noodles with crunchy veg.",
     ["12 oz spaghetti or rice noodles", "1/3 cup peanut butter", "3 tbsp soy sauce", "2 tbsp honey", "1 lime", "1 tbsp sriracha",
      "1 red bell pepper, sliced", "2 cups shredded red cabbage", "1/4 cup peanuts, chopped", "Fresh cilantro"],
     ["Cook the noodles; drain, saving 1/2 cup water.",
      "Whisk peanut butter, soy sauce, honey, lime juice and sriracha with the noodle water until smooth.",
      "{cook}; set aside.",
      "Stir-fry the pepper and cabbage in 1 tbsp oil 2 minutes.",
      "Toss in the noodles, {p} and sauce; top with peanuts and cilantro."]),
]
for pat, blurb, ing, steps in NOODLE:
    for key in ["chicken", "beef", "shrimp", "pork", "tofu"]:
        P, p, ping, cook = BITE[key]
        add(pat.format(P=P), "LD", 30, 4, blurb, [ping] + ing + ["2 tbsp vegetable oil"],
            [s.format(cook=cook, p=p) for s in steps])

# ---------- C. fried rice ----------
FR = [
    ("{P} Fried Rice", "Better-than-takeout fried rice in one pan.",
     ["1 cup frozen peas and carrots", "1 onion, diced"], ["3 tbsp soy sauce", "1 tsp sesame oil"],
     "Stir in the soy sauce and sesame oil", ""),
    ("Pineapple {P} Fried Rice", "Sweet pineapple, cashews and a hint of curry.",
     ["1 1/2 cups pineapple, diced", "1 red bell pepper, diced", "1/2 cup cashews"], ["3 tbsp soy sauce", "1 tsp curry powder"],
     "Stir in the soy sauce and curry powder", " and cashews"),
    ("Kimchi {P} Fried Rice", "Tangy, spicy kimchi rice topped with a runny egg.",
     ["1 cup kimchi, chopped, plus 2 tbsp juice", "1 onion, diced"], ["1 tbsp gochujang", "1 tbsp soy sauce", "1 tsp sesame oil"],
     "Stir in the kimchi juice, gochujang, soy sauce and sesame oil", ""),
    ("Thai Basil {P} Fried Rice", "Fragrant with basil, fish sauce and chiles.",
     ["1 onion, sliced", "2 Thai or serrano chiles, sliced", "1 cup fresh basil leaves"], ["2 tbsp fish sauce", "1 tbsp oyster sauce", "1 tsp sugar"],
     "Stir in the fish sauce, oyster sauce and sugar", ", folding in the basil at the end"),
]
for pat, blurb, veg, sauce, sstep, fin in FR:
    for key in ["chicken", "beef", "shrimp", "pork", "tofu"]:
        P, p, ping, cook = BITE[key]
        add(pat.format(P=P), "LD", 25, 4, blurb,
            ["3 cups cooked rice, cold", ping, "2 eggs, beaten"] + veg + ["2 cloves garlic, minced"] + sauce + ["2 tbsp vegetable oil", "3 green onions, sliced"],
            [f"{cook}; set aside.",
             "Scramble the eggs in the hot pan until just set and add them to the plate.",
             f"Add the remaining oil and stir-fry the {join([short(v) for v in veg if 'basil' not in v and 'cashew' not in v] + ['garlic'])} 3 minutes.",
             "Add the rice, pressing it against the pan, and fry 4 minutes until hot and a little crisp.",
             f"{sstep}, then return the {p} and eggs{fin}. Finish with green onions."])

# ---------- D. curries ----------
CURRY = [
    ("Thai Red Curry with {P}", "Coconut red curry with green beans and basil.",
     ["3 tbsp red curry paste", "1 can (14 oz) coconut milk", "1/2 cup chicken or vegetable broth", "1 tbsp fish sauce",
      "1 tbsp brown sugar", "1 red bell pepper, sliced", "1 cup green beans, trimmed", "1 lime", "Fresh basil leaves"],
     ["Fry the curry paste in 1 tbsp oil 1 minute until fragrant.",
      "Add coconut milk, broth, fish sauce and brown sugar; simmer 5 minutes.",
      "Add the pepper and green beans and simmer 5 minutes.",
      "Return the {p} and simmer 3 to 5 minutes until hot; finish with lime juice and basil."]),
    ("Thai Yellow Curry with {P}", "Mild, golden curry with potatoes and carrots.",
     ["3 tbsp yellow curry paste", "1 can (14 oz) coconut milk", "1 cup chicken or vegetable broth", "2 Yukon Gold potatoes, cubed",
      "1 carrot, sliced", "1 onion, sliced", "1 tbsp fish sauce", "1 tsp brown sugar"],
     ["Cook the onion in 1 tbsp oil 3 minutes, then fry the curry paste 1 minute.",
      "Add coconut milk, broth, potatoes and carrot; simmer 15 minutes until the potatoes are tender.",
      "Stir in fish sauce and sugar.",
      "Return the {p} and simmer 3 to 5 minutes until hot."]),
    ("Panang Curry with {P}", "Thick, nutty curry with a touch of sweetness.",
     ["3 tbsp panang or red curry paste", "1 can (14 oz) coconut milk", "2 tbsp peanut butter", "1 tbsp fish sauce", "1 tbsp brown sugar",
      "1 red bell pepper, sliced", "1 lime", "Fresh basil leaves"],
     ["Simmer 1/2 cup of the coconut milk until it bubbles, then fry the curry paste in it 2 minutes.",
      "Add the rest of the coconut milk, peanut butter, fish sauce and brown sugar; simmer 5 minutes.",
      "Add the pepper and cook 3 minutes.",
      "Return the {p}, simmer 3 to 5 minutes and finish with lime juice and basil."]),
    ("Butter {P}", "Silky, mildly spiced tomato cream sauce.",
     ["3 tbsp butter", "1 onion, diced", "4 cloves garlic, minced", "1 tbsp fresh ginger, grated", "2 tsp garam masala",
      "1 tsp cumin", "1/2 tsp chili powder", "1 can (15 oz) tomato sauce", "3/4 cup heavy cream", "Fresh cilantro"],
     ["Melt the butter and cook the onion 6 minutes until soft.",
      "Add garlic, ginger, garam masala, cumin and chili powder; cook 1 minute.",
      "Add the tomato sauce and simmer 10 minutes, then stir in the cream.",
      "Return the {p} and simmer 5 minutes. Top with cilantro."]),
    ("{P} Tikka Masala", "Smoky, creamy tomato curry with warm spices.",
     ["1/2 cup plain yogurt", "2 tbsp garam masala", "1 onion, diced", "4 cloves garlic, minced", "1 tbsp fresh ginger, grated",
      "1 can (15 oz) tomato sauce", "1 cup heavy cream", "1 tsp paprika", "2 tbsp butter"],
     ["(Optional) toss the {p} with the yogurt and 1 tbsp garam masala before cooking for extra flavour.",
      "Melt the butter and cook the onion 5 minutes; add garlic, ginger, paprika and the remaining garam masala for 1 minute.",
      "Add the tomato sauce and simmer 10 minutes, then stir in the cream.",
      "Return the {p} and simmer 5 to 8 minutes."]),
    ("Coconut Curry with {P} and Spinach", "Everyday coconut curry that comes together fast.",
     ["1 onion, diced", "3 cloves garlic, minced", "1 tbsp fresh ginger, grated", "2 tbsp curry powder", "1 can (14 oz) coconut milk",
      "1 can (14 oz) diced tomatoes", "3 cups spinach", "1 lime"],
     ["Cook the onion in 1 tbsp oil 5 minutes; add garlic, ginger and curry powder for 1 minute.",
      "Add coconut milk and tomatoes and simmer 10 minutes.",
      "Return the {p} and simmer 5 minutes.",
      "Stir in the spinach until wilted and finish with lime juice."]),
]
for pat, blurb, ing, steps in CURRY:
    for key in ["chicken", "shrimp", "tofu", "chickpea"]:
        P, p, ping, cook = BITE[key]
        name = pat.format(P=("Chickpeas" if key == "chickpea" and pat.startswith("Butter") else P))
        add(name, "D", 35, 4, blurb, [ping] + ing + ["1 tbsp vegetable oil", "Cooked rice for serving"],
            [f"{cook}; set aside."] + [s.format(p=p) for s in steps] + ["Serve over rice."])

# ---------- E. Mexican-style fillings x formats ----------
FILL = [
    ("Chipotle Chicken", "chipotle chicken", 25, False, False,
     ["1 1/2 lb boneless chicken thighs", "2 chipotle peppers in adobo, minced, plus 1 tbsp sauce", "2 cloves garlic, minced", "1 tsp cumin", "1 lime", "1 tbsp olive oil"],
     ["Rub the chicken with the chipotles, adobo sauce, garlic, cumin, lime juice and salt.",
      "Cook in the oil over medium-high heat 5 to 6 minutes a side until cooked through, then rest and chop."],
     ["1/2 red onion, diced", "Fresh cilantro", "Crumbled cotija cheese"], "Smoky chipotle chicken"),
    ("Carne Asada", "steak", 40, False, False,
     ["1 1/2 lb flank or skirt steak", "2 limes", "1 orange", "3 cloves garlic, minced", "1 tsp cumin", "1 tsp chili powder", "2 tbsp olive oil"],
     ["Marinate the steak in the lime and orange juice, garlic, cumin, chili powder, oil and salt for at least 20 minutes.",
      "Sear in a very hot skillet or on the grill 4 to 5 minutes a side; rest 5 minutes and slice thin against the grain."],
     ["1/2 white onion, diced", "Fresh cilantro", "1 cup pico de gallo"], "Citrus-marinated steak"),
    ("Chorizo and Potato", "chorizo and potatoes", 30, False, False,
     ["3/4 lb fresh Mexican chorizo", "2 Yukon Gold potatoes, diced small", "1/2 onion, diced"],
     ["Brown the chorizo, breaking it up; lift out with a slotted spoon.",
      "Cook the potatoes and onion in the chorizo fat, covered, 10 to 12 minutes until tender and crisp at the edges, then stir the chorizo back in."],
     ["1 avocado, diced", "Crumbled queso fresco"], "Spicy chorizo and crispy potatoes"),
    ("Al Pastor-Style Pork", "pork and pineapple", 30, False, False,
     ["1 1/2 lb pork tenderloin, sliced thin", "2 tbsp chili powder", "1 tsp cumin", "1 tsp dried oregano", "2 tbsp white vinegar", "1 cup pineapple, diced", "1 tbsp vegetable oil"],
     ["Toss the pork with chili powder, cumin, oregano, vinegar and salt.",
      "Sear in the hot oil 5 to 6 minutes until browned and cooked through, adding the pineapple for the last 2 minutes to char."],
     ["1/2 white onion, diced", "Fresh cilantro", "1 lime"], "Chili-rubbed pork with charred pineapple"),
    ("Crispy Chickpea", "crispy chickpeas", 30, True, False,
     ["2 cans (15 oz) chickpeas, drained and patted dry", "1 tsp smoked paprika", "1 tsp cumin", "1/2 tsp garlic powder", "2 tbsp olive oil"],
     ["Heat the oven to 425°F. Toss the chickpeas with oil, paprika, cumin, garlic powder and salt.",
      "Roast 20 to 25 minutes, shaking the pan halfway, until crisp."],
     ["2 cups shredded cabbage", "1/2 cup sour cream", "1 lime"], "Smoky roasted chickpeas"),
    ("Blackened Fish", "blackened fish", 20, False, False,
     ["1 1/2 lb cod or tilapia fillets", "1 tbsp Cajun or blackening seasoning", "2 tbsp butter"],
     ["Pat the fish dry and coat both sides with the seasoning.",
      "Cook in the butter in a very hot skillet 3 minutes a side until it flakes, then break into chunks."],
     ["2 cups shredded cabbage", "1 mango, diced", "1 lime"], "Spice-crusted flaky fish"),
    ("Ground Turkey", "turkey", 20, False, False,
     ["1 lb ground turkey", "2 tbsp taco seasoning", "1/3 cup water", "1/2 onion, diced"],
     ["Brown the turkey with the onion, breaking it up, about 7 minutes.",
      "Stir in the taco seasoning and water and simmer 4 minutes until thick."],
     ["1 cup shredded lettuce", "1 tomato, diced", "1 cup shredded cheddar cheese"], "Lean seasoned turkey"),
    ("Sweet Potato and Black Bean", "sweet potato and black beans", 35, True, True,
     ["2 sweet potatoes, diced small", "1 can (15 oz) black beans, drained", "1 tsp chili powder", "1 tsp cumin", "2 tbsp olive oil"],
     ["Heat the oven to 425°F. Toss the sweet potatoes with oil, chili powder, cumin and salt; roast 20 to 25 minutes until tender.",
      "Warm the black beans and fold in the sweet potatoes."],
     ["1 avocado, diced", "Crumbled feta or cotija", "Fresh cilantro"], "Roasted sweet potato with black beans"),
    ("Korean BBQ Beef", "Korean beef", 30, False, False,
     ["1 1/2 lb flank steak, sliced thin", "3 tbsp soy sauce", "2 tbsp brown sugar", "1 tbsp gochujang", "1 tsp sesame oil", "2 cloves garlic, minced", "1 tbsp vegetable oil"],
     ["Toss the beef with soy sauce, brown sugar, gochujang, sesame oil and garlic; rest 15 minutes.",
      "Sear in the hot oil in batches 2 to 3 minutes until caramelised."],
     ["2 cups shredded cabbage", "1 cucumber, thinly sliced", "3 green onions, sliced", "1 tsp sesame seeds"], "Sweet-spicy Korean-style beef"),
    ("Buffalo Cauliflower", "buffalo cauliflower", 35, True, False,
     ["1 head cauliflower, cut in small florets", "1/3 cup buffalo sauce", "2 tbsp olive oil", "1/2 tsp garlic powder"],
     ["Heat the oven to 425°F. Toss the cauliflower with oil, garlic powder and salt; roast 20 minutes.",
      "Toss with the buffalo sauce and roast 5 minutes more."],
     ["1/4 cup ranch dressing", "1 celery stalk, diced", "Crumbled blue cheese"], "Spicy roasted buffalo cauliflower"),
    ("Cilantro Lime Shrimp", "shrimp", 20, False, False,
     ["1 1/2 lb shrimp, peeled", "2 limes", "3 cloves garlic, minced", "1/2 tsp chili powder", "1/4 cup fresh cilantro, chopped", "1 tbsp olive oil"],
     ["Toss the shrimp with garlic, chili powder, the juice of 1 lime and salt.",
      "Cook in the hot oil 1 to 2 minutes a side until pink, then stir in the cilantro and remaining lime juice."],
     ["1 avocado, diced", "2 cups shredded cabbage", "1/2 cup sour cream"], "Zesty garlic-lime shrimp"),
    ("Smoky Mushroom", "mushrooms", 20, True, False,
     ["1 1/2 lb cremini or portobello mushrooms, sliced", "1/2 onion, sliced", "1 tsp smoked paprika", "1 tsp cumin", "2 cloves garlic, minced", "2 tbsp olive oil"],
     ["Cook the mushrooms in the oil over high heat without stirring for 3 minutes, then stir and cook 5 more until browned.",
      "Add onion, garlic, paprika, cumin and salt; cook 4 minutes."],
     ["Crumbled queso fresco", "Fresh cilantro", "1 lime"], "Meaty, smoky mushrooms"),
    ("Green Chile Chicken", "green chile chicken", 30, False, False,
     ["1 1/2 lb chicken breast", "1 cup salsa verde", "1 can (4 oz) diced green chiles", "1 tsp cumin"],
     ["Simmer the chicken in the salsa verde, green chiles and cumin, covered, 20 minutes until cooked through.",
      "Shred with two forks and stir into the sauce."],
     ["1/2 cup sour cream", "Fresh cilantro", "4 radishes, thinly sliced"], "Tangy shredded salsa verde chicken"),
]
for F, fn, ft, veg, beans, fing, fsteps, tops, fblurb in FILL:
    tshort = join([short(t) for t in tops])
    bean_line = [] if beans else ["1 can (15 oz) black beans, drained"]
    add(f"{F} Tacos", "LD", ft + 5, 4, f"{fblurb} in warm tortillas.",
        fing + ["8 small corn or flour tortillas"] + tops,
        fsteps + ["Warm the tortillas in a dry skillet or wrapped in foil in the oven.",
                  f"Fill the tortillas with the {fn} and finish with {tshort}."])
    add(f"{F} Burritos", "LD", ft + 10, 4, f"{fblurb} rolled up with rice, beans and cheese.",
        fing + ["4 large flour tortillas", "2 cups cooked rice"] + bean_line + ["1 cup shredded Monterey Jack cheese", "1/2 cup salsa"] + tops,
        fsteps + [("Warm the beans. " if bean_line else "") + "Warm the tortillas so they fold without tearing.",
                  f"Down the centre of each tortilla lay {join(['rice'] + (['beans'] if bean_line else []) + [f'the {fn}', 'cheese', 'salsa'] + [short(t) for t in tops])}.",
                  "Fold in the sides and roll up tightly. For a crisp outside, toast seam-side down in a skillet 2 minutes a side."])
    add(f"{F} Quesadillas", "L", ft + 10, 4, f"{fblurb} with lots of melted cheese.",
        fing + ["4 large flour tortillas", "2 cups shredded Monterey Jack cheese", "1 tbsp butter", "Sour cream and salsa for serving"] + tops[:1],
        fsteps + [f"Chop the {fn} into small pieces.",
                  f"Sprinkle cheese over half of each tortilla, add the {fn}, then more cheese, and fold over.",
                  "Cook in a little butter over medium heat 2 to 3 minutes a side until golden and melted.",
                  f"Cut into wedges and serve with sour cream, salsa and {short(tops[0])}."])
    add(f"{F} Burrito Bowl", "LD", ft + 10, 4, f"{fblurb} over lime rice with all the toppings.",
        fing + ["2 cups cooked rice"] + bean_line + ["1 cup corn", "1 avocado, diced", "1/2 cup salsa", "1 lime"] + tops,
        fsteps + [f"Warm the {'beans and ' if bean_line else ''}corn together.",
                  "Squeeze half the lime over the rice and stir.",
                  f"Divide the rice among bowls and top with {join((['beans'] if bean_line else []) + ['corn', f'the {fn}', 'avocado', 'salsa'] + [short(t) for t in tops])}."])
    add(f"Sheet Pan {F} Nachos", "LD", ft + 15, 4, f"{fblurb} piled on chips and baked until bubbly.",
        fing + ["1 bag (11 oz) tortilla chips", "2 cups shredded cheddar cheese"] + bean_line + ["1 jalapeño, sliced", "1/2 cup sour cream", "1/2 cup salsa"] + tops,
        fsteps + ["Heat the oven to 400°F and line a sheet pan with foil.",
                  f"Spread the chips on the pan and top with {'the beans, ' if bean_line else ''}the {fn} and cheese.",
                  "Bake 8 to 10 minutes until the cheese melts.",
                  f"Top with {join(['jalapeño'] + [short(t) for t in tops] + ['salsa', 'sour cream'])}."])

# ---------- F. pastas ----------
ADDIN = {
    "chicken": ("Chicken", "the chicken", ["1 lb chicken breast, cut in bite-size pieces"],
                "Cook the chicken in 1 tbsp olive oil in a large skillet over medium-high heat 6 to 7 minutes until golden and cooked through; set aside."),
    "sausage": ("Sausage", "the sausage", ["1 lb Italian sausage, casings removed"],
                "Brown the sausage in a large skillet, breaking it up, 6 to 7 minutes; set aside."),
    "shrimp": ("Shrimp", "the shrimp", ["1 lb shrimp, peeled and deveined"],
               "Cook the shrimp in 1 tbsp olive oil in a large skillet 1 to 2 minutes a side until pink; set aside."),
    "mushroom": ("Mushrooms and Spinach", "the mushrooms and spinach", ["8 oz mushrooms, sliced", "3 cups spinach"],
                 "Brown the mushrooms in 1 tbsp olive oil in a large skillet 6 minutes; set aside. (The spinach goes in at the end.)"),
    "broccoli": ("Broccoli", "the broccoli", ["3 cups broccoli florets"],
                 "Add the broccoli to the pasta pot for the last 3 minutes of cooking and drain together."),
    "asparagus": ("Asparagus", "the asparagus", ["1 lb asparagus, cut in 2-inch pieces"],
                  "Cook the asparagus in 1 tbsp olive oil in a large skillet 4 minutes until crisp-tender; set aside."),
}
PASTA = [
    ("Penne alla Vodka with {A}", "1 lb penne pasta", "Creamy tomato sauce with a gentle kick.",
     ["2 tbsp butter", "1/2 onion, finely diced", "3 cloves garlic, minced", "3 tbsp tomato paste", "1/4 cup vodka (optional)",
      "3/4 cup heavy cream", "1/2 cup grated parmesan", "1/4 tsp red pepper flakes"],
     ["Melt the butter in the skillet and cook the onion 4 minutes, then garlic and pepper flakes 1 minute.",
      "Stir in the tomato paste and cook 2 minutes until it darkens; add the vodka and simmer 1 minute.",
      "Pour in the cream, simmer 2 minutes and stir in the parmesan."], None,
     ["chicken", "sausage", "shrimp", "mushroom"]),
    ("Garlic Parmesan Spaghetti with {A}", "1 lb spaghetti", "Olive oil, golden garlic and lots of parmesan.",
     ["1/3 cup olive oil", "6 cloves garlic, thinly sliced", "1/4 tsp red pepper flakes", "2/3 cup grated parmesan",
      "1/4 cup fresh parsley, chopped", "1 lemon"],
     ["Warm the olive oil in the skillet over low heat and cook the garlic and pepper flakes 2 to 3 minutes until pale gold."],
     "Toss in the parmesan, parsley and lemon juice.", ["chicken", "shrimp", "broccoli", "mushroom"]),
    ("Lemon Cream Linguine with {A}", "1 lb linguine", "Light, lemony cream sauce.",
     ["2 tbsp butter", "3 cloves garlic, minced", "1 cup heavy cream", "2 lemons", "1/2 cup grated parmesan"],
     ["Melt the butter in the skillet and cook the garlic 1 minute.",
      "Add the cream with the zest of both lemons and the juice of one; simmer 3 minutes.",
      "Stir in the parmesan."], "Taste and add more lemon juice if you like.", ["chicken", "shrimp", "asparagus", "mushroom"]),
    ("Sun-Dried Tomato Rigatoni with {A}", "1 lb rigatoni", "Creamy, tangy and a little bit fancy.",
     ["1/2 cup sun-dried tomatoes in oil, chopped", "3 cloves garlic, minced", "1 cup heavy cream", "1/2 cup chicken broth",
      "1/2 cup grated parmesan", "1 tsp Italian seasoning", "2 cups baby spinach"],
     ["Cook the sun-dried tomatoes and garlic in the skillet 1 minute.",
      "Add the cream, broth and Italian seasoning; simmer 4 minutes, then stir in the parmesan.",
      "Stir in the spinach until it wilts."], None, ["chicken", "sausage", "shrimp"]),
    ("Penne Arrabbiata with {A}", "1 lb penne pasta", "Spicy garlic tomato sauce.",
     ["3 tbsp olive oil", "4 cloves garlic, minced", "1/2 tsp red pepper flakes", "1 can (28 oz) crushed tomatoes",
      "1 tsp dried oregano", "Fresh basil", "Parmesan for serving"],
     ["Warm the olive oil in the skillet and cook the garlic and pepper flakes 1 minute.",
      "Add the tomatoes and oregano and simmer 12 minutes until slightly thick."],
     "Tear in the basil and serve with parmesan.", ["sausage", "shrimp", "chicken", "mushroom"]),
    ("Pesto Farfalle with {A}", "1 lb farfalle pasta", "Basil pesto, tomatoes and toasted pine nuts.",
     ["1/2 cup basil pesto", "1 cup cherry tomatoes, halved", "1/3 cup grated parmesan", "2 tbsp pine nuts, toasted"],
     ["Add the tomatoes to the skillet and cook 2 minutes until they soften."],
     "Stir in the pesto and parmesan off the heat and scatter with pine nuts.", ["shrimp", "sausage", "broccoli", "mushroom"]),
    ("Fettuccine Alfredo with {A}", "1 lb fettuccine", "Rich, classic parmesan cream sauce.",
     ["4 tbsp butter", "3 cloves garlic, minced", "1 1/2 cups heavy cream", "1 cup grated parmesan", "Pinch of nutmeg"],
     ["Melt the butter in the skillet and cook the garlic 1 minute.",
      "Add the cream and simmer 3 minutes, then whisk in the parmesan and nutmeg until smooth."], None,
     ["shrimp", "broccoli", "mushroom", "sausage"]),
    ("Marinara Rigatoni with {A}", "1 lb rigatoni", "Simple, hearty red-sauce pasta.",
     ["3 cloves garlic, minced", "1 jar (24 oz) marinara sauce", "1/4 tsp red pepper flakes", "1/2 cup grated parmesan", "Fresh basil"],
     ["Cook the garlic and pepper flakes in the skillet 1 minute.", "Add the marinara and simmer 8 minutes."],
     "Top with parmesan and basil.", ["sausage", "chicken", "mushroom", "shrimp"]),
    ("Creamy Cajun Penne with {A}", "1 lb penne pasta", "Spicy Cajun cream sauce with peppers.",
     ["2 tsp Cajun seasoning", "1 red bell pepper, sliced", "3 cloves garlic, minced", "1 cup heavy cream", "1/2 cup grated parmesan", "1 tbsp butter"],
     ["Melt the butter in the skillet and cook the pepper 3 minutes, then garlic and Cajun seasoning 1 minute.",
      "Add the cream, simmer 3 minutes and stir in the parmesan."], None, ["shrimp", "sausage"]),
]
for pat, pasta, blurb, ing, steps, finish, adds in PASTA:
    for a in adds:
        A, ret, aing, astep = ADDIN[a]
        oil = [] if any("olive oil" in i for i in ing) else ["1 tbsp olive oil"]
        add(pat.format(A=A), "D", 30, 4, blurb, [pasta] + aing + ing + oil + ["Salt and pepper"],
            [f"Cook the {short(pasta)} in well-salted boiling water until al dente; save 1 cup of pasta water, then drain.",
             astep] + steps +
            [f"Add the pasta and {ret}, tossing with splashes of pasta water until saucy." + (" " + finish if finish else "") + " Season with salt and pepper."])

# ---------- G. sheet pan dinners ----------
SPP = {  # name, noun, ingredient, roast minutes, doneness
    "chicken": ("Chicken Thighs", "chicken", "6 bone-in, skin-on chicken thighs", 35, "until the skin is crisp and the meat reaches 175°F"),
    "sausage": ("Sausage", "sausage", "1 1/2 lb smoked sausage, sliced into coins", 20, "until browned at the edges"),
    "salmon": ("Salmon", "salmon", "4 salmon fillets", 13, "until it flakes easily"),
    "shrimp": ("Shrimp", "shrimp", "1 1/2 lb large shrimp, peeled", 8, "until pink"),
    "pork": ("Pork Chops", "pork chops", "4 boneless pork chops, about 1 inch thick", 18, "until 145°F inside"),
    "tofu": ("Tofu", "tofu", "2 blocks (14 oz) extra-firm tofu, pressed and cubed", 30, "until golden at the edges"),
}
SPS = [
    ("Lemon Herb", ["2 lemons", "3 cloves garlic, minced", "1 tsp dried thyme", "1 tsp dried oregano"],
     ["1 lb baby potatoes, halved", "1 lb green beans, trimmed"], 30, "Squeeze the lemons over everything before serving.", "Zesty lemon, garlic and herbs."),
    ("Honey Mustard", ["3 tbsp Dijon mustard", "2 tbsp honey", "2 cloves garlic, minced"],
     ["1 lb baby potatoes, halved", "2 cups Brussels sprouts, halved"], 30, "Spoon any pan juices over the top.", "Sweet and tangy honey mustard glaze."),
    ("Fajita", ["2 tsp chili powder", "1 tsp cumin", "1 tsp garlic powder", "1 tsp smoked paprika", "1 lime", "8 flour tortillas"],
     ["2 bell peppers, sliced", "1 red onion, sliced"], 20, "Squeeze the lime over and serve in warm tortillas.", "All the fajita flavour, none of the standing at the stove."),
    ("BBQ", ["1/2 cup BBQ sauce", "1 tsp smoked paprika"],
     ["2 sweet potatoes, cubed", "1 red onion, cut in wedges"], 30, "Serve with extra BBQ sauce.", "Smoky-sweet with roasted sweet potatoes."),
    ("Balsamic", ["3 tbsp balsamic vinegar", "1 tbsp honey", "3 cloves garlic, minced", "1 tsp Italian seasoning"],
     ["2 cups broccoli florets", "1 cup cherry tomatoes", "1 red onion, cut in wedges"], 20, "Drizzle with a little extra balsamic.", "Tangy balsamic glaze and blistered tomatoes."),
    ("Cajun", ["1 tbsp Cajun seasoning", "1/2 tsp garlic powder"],
     ["1 lb baby potatoes, halved", "2 ears corn, cut in thirds", "1 zucchini, sliced"], 30, "Serve with lemon wedges and hot sauce.", "A spicy, one-pan Cajun feast."),
    ("Teriyaki", ["1/2 cup teriyaki sauce", "1 tsp sesame seeds", "2 green onions, sliced", "Cooked rice for serving"],
     ["3 cups broccoli florets", "1 red bell pepper, sliced", "1 cup snap peas"], 18, "Sprinkle with sesame seeds and green onions and serve over rice.", "Glazed teriyaki with crisp-roasted veg."),
    ("Greek", ["2 tbsp lemon juice", "3 cloves garlic, minced", "2 tsp dried oregano", "1/2 cup crumbled feta", "1/2 cup kalamata olives"],
     ["1 lb baby potatoes, halved", "1 red onion, cut in wedges", "1 zucchini, sliced"], 30, "Scatter the feta and olives over the pan before serving.", "Lemon, oregano, feta and olives."),
]
for S, sing, veg, V, finish, blurb in SPS:
    for key, (P, p, ping, R, done) in SPP.items():
        glaze = S in ("BBQ", "Teriyaki")
        seasoning = [x for x in sing if not any(k in x for k in ("tortillas", "feta", "olives", "sesame", "green onions", "rice"))]
        if glaze:
            sstep = f"Season the {p} with 1 tbsp olive oil, salt and pepper{', and the smoked paprika' if S == 'BBQ' else ''}."
        else:
            sstep = f"Stir together {join(['2 tbsp olive oil'] + [short(x) for x in seasoning] + ['salt', 'pepper'])}, and coat the {p} in it."
        vshort = join([short(v) for v in veg])
        if R >= V:
            roast = [f"Spread the {p} on the pan and roast {R - V} minutes." if R > V else f"Spread the {p} on the pan.",
                     f"Toss the {vshort} with 1 tbsp olive oil and salt, add them around the {p} and roast {V} minutes more, {done}."]
        else:
            roast = [f"Toss the {vshort} with 1 tbsp olive oil and salt, spread on the pan and roast {V - R} minutes.",
                     f"Push the vegetables aside, add the {p} and roast {R} minutes more, {done}."]
        if glaze:
            roast.append(f"Brush the {short(sing[0])} over the {p} and roast 3 to 5 minutes more until sticky.")
        add(f"Sheet Pan {S} {P}", "D", max(R, V) + 15, 4, blurb,
            [ping] + veg + sing + ["3 tbsp olive oil", "Salt and pepper"],
            ["Heat the oven to 425°F and line a large sheet pan with foil or parchment.", sstep] + roast + [finish])

# ---------- H. bowls ----------
BASE = {
    "quinoa": ("quinoa", "1 cup quinoa", "Rinse the quinoa and simmer in 2 cups water, covered, 15 minutes; fluff with a fork."),
    "rice": ("rice", "1 1/2 cups jasmine rice", "Cook the rice according to the package."),
    "brown": ("brown rice", "1 1/2 cups brown rice", "Cook the brown rice according to the package."),
    "farro": ("farro", "1 1/2 cups farro", "Simmer the farro in salted water 25 to 30 minutes until tender; drain."),
}
BOWL = [
    ("Mediterranean", "quinoa", ["1 cucumber, diced", "1 cup cherry tomatoes, halved", "1/2 cup kalamata olives", "1/2 cup crumbled feta", "1/2 cup hummus"],
     ["3 tbsp olive oil", "2 tbsp lemon juice", "1 tsp dried oregano"], "lemon-oregano dressing", None, "Fresh and bright with hummus and feta."),
    ("Hawaiian", "rice", ["1 cup pineapple, diced", "1 cup shelled edamame", "1 avocado, sliced", "1 cucumber, sliced"],
     ["1/3 cup teriyaki sauce", "1 tsp sesame seeds"], "teriyaki drizzle", None, "Sweet pineapple, edamame and teriyaki."),
    ("Harvest", "farro", ["2 sweet potatoes, cubed", "2 cups chopped kale", "1 apple, thinly sliced", "1/4 cup pecans"],
     ["3 tbsp olive oil", "1 tbsp maple syrup", "1 tbsp Dijon mustard", "2 tbsp apple cider vinegar"], "maple-Dijon dressing",
     "Toss the sweet potatoes with 1 tbsp oil and salt and roast at 425°F for 25 minutes.", "Hearty grains, roasted sweet potato and apple."),
    ("Thai Peanut", "brown", ["2 cups shredded red cabbage", "1 carrot, shredded", "1 cucumber, sliced", "1/4 cup peanuts, chopped", "Fresh cilantro"],
     ["3 tbsp peanut butter", "2 tbsp soy sauce", "1 tbsp honey", "1 lime", "1 tsp sriracha"], "peanut sauce", None, "Crunchy veg with a creamy peanut sauce."),
    ("Bibimbap-Style", "rice", ["3 cups spinach", "1 carrot, cut in matchsticks", "1 cucumber, sliced", "4 eggs", "1 cup kimchi"],
     ["2 tbsp gochujang", "1 tbsp sesame oil", "1 tbsp honey", "1 tbsp rice vinegar"], "gochujang sauce",
     "Wilt the spinach in a hot pan 1 minute, then fry the eggs sunny side up.", "Korean-inspired rice bowl with a fried egg."),
    ("Green Goddess", "quinoa", ["2 cups chopped kale", "1 avocado, sliced", "1 cucumber, diced", "1 cup shelled edamame"],
     ["1/2 cup plain Greek yogurt", "1 cup fresh herbs (basil, parsley, chives)", "1 lemon", "1 clove garlic"], "green goddess dressing", None,
     "Packed with greens and a creamy herb dressing."),
    ("Chimichurri", "rice", ["1 cup cherry tomatoes, halved", "1 avocado, sliced", "1/2 red onion, thinly sliced", "1 cup corn"],
     ["1 cup fresh parsley, finely chopped", "3 cloves garlic, minced", "1/3 cup olive oil", "2 tbsp red wine vinegar", "1/2 tsp red pepper flakes"],
     "chimichurri", None, "Punchy garlic-herb chimichurri over everything."),
]
for T, b, tops, sauce, sname, prep, blurb in BOWL:
    bname, bing, bstep = BASE[b]
    for key in ["chicken", "salmon", "shrimp", "tofu", "steak"]:
        P, p, ping, cook = WHOLE[key]
        mix = "Blend" if T == "Green Goddess" else ("Stir together" if T == "Chimichurri" else "Whisk")
        tshort = join([short(t) if "eggs" not in t else "a fried egg" for t in tops])
        add(f"{T} {P} Bowl", "LD", 40 if b == "farro" else 35, 4, blurb,
            [bing, ping] + tops + sauce + ["Salt and pepper"],
            [bstep] + ([prep] if prep else []) +
            [f"{mix} the {join([short(s) for s in sauce])} with salt to make the {sname}.",
             f"{cook}.",
             f"Divide the {bname} among bowls, top with {join([f'the {p}'] + [short(t) if 'eggs' not in t else 'a fried egg' for t in tops])}, and drizzle with the {sname}."])

# ---------- I/J. salads and wraps ----------
SALAD = [
    ("Asian Sesame", ["6 cups chopped romaine or napa cabbage"], ["1 cup shredded carrots", "1 cup shelled edamame", "1 can (11 oz) mandarin oranges, drained", "1/2 cup crispy wonton strips"],
     ["3 tbsp rice vinegar", "2 tbsp soy sauce", "1 tbsp honey", "1 tbsp sesame oil", "1 tsp fresh ginger, grated"], "sesame dressing", "Crunchy, sweet and nutty."),
    ("Southwest Chopped", ["6 cups chopped romaine lettuce"], ["1 can (15 oz) black beans, drained", "1 cup corn", "1 cup cherry tomatoes, halved", "1 avocado, diced", "1 cup shredded cheddar cheese", "1 cup tortilla strips"],
     ["1/2 cup ranch dressing", "2 tbsp salsa", "1/2 tsp chili powder"], "salsa ranch", "Black beans, corn and a creamy salsa ranch."),
    ("Greek", ["6 cups chopped romaine lettuce"], ["1 cucumber, sliced", "1 cup cherry tomatoes, halved", "1/2 red onion, thinly sliced", "1/2 cup kalamata olives", "3/4 cup crumbled feta"],
     ["1/4 cup olive oil", "2 tbsp red wine vinegar", "1 tsp dried oregano", "1 clove garlic, minced"], "red wine vinaigrette", "Crisp and briny with plenty of feta."),
    ("Strawberry Spinach", ["6 cups baby spinach"], ["2 cups strawberries, sliced", "1/2 cup crumbled goat cheese", "1/3 cup candied pecans", "1/4 red onion, thinly sliced"],
     ["1/4 cup olive oil", "2 tbsp balsamic vinegar", "1 tbsp honey", "1 tsp Dijon mustard"], "balsamic vinaigrette", "Sweet berries, goat cheese and candied pecans."),
    ("BBQ Ranch", ["6 cups chopped romaine lettuce"], ["1 cup corn", "1 cup cherry tomatoes, halved", "1 cup shredded cheddar cheese", "1/2 cup crispy fried onions", "4 slices bacon, cooked and crumbled"],
     ["1/2 cup ranch dressing", "3 tbsp BBQ sauce"], "BBQ ranch", "Smoky, cheesy and crunchy."),
    ("Kale Caesar", ["1 bunch kale, stems removed, finely chopped"], ["1 cup croutons", "1/2 cup shaved parmesan"],
     ["1/3 cup Caesar dressing", "1 lemon"], "lemony Caesar dressing", "Hearty kale that stands up to a bold dressing."),
    ("Harvest Apple", ["6 cups mixed greens"], ["1 apple, thinly sliced", "1/2 cup dried cranberries", "1/2 cup crumbled feta or blue cheese", "1/3 cup walnuts, toasted"],
     ["1/4 cup olive oil", "2 tbsp apple cider vinegar", "1 tbsp maple syrup", "1 tsp Dijon mustard"], "cider vinaigrette", "Apples, cranberries and toasted walnuts."),
    ("Thai Crunch", ["4 cups shredded napa cabbage", "2 cups shredded red cabbage"], ["1 red bell pepper, thinly sliced", "1 carrot, shredded", "1/2 cup peanuts", "Fresh cilantro", "3 green onions, sliced"],
     ["3 tbsp peanut butter", "2 tbsp soy sauce", "1 tbsp honey", "1 lime", "1 tbsp rice vinegar"], "peanut dressing", "Loads of crunch and a peanut-lime dressing."),
]
for S, greens, extras, dress, dname, blurb in SALAD:
    gs, es, ds = join([short(g) for g in greens]), join([short(e) for e in extras]), join([short(d) for d in dress])
    ge = join([short(x) for x in greens + extras])
    kale = ["Massage the kale with a pinch of salt for 1 minute until it softens."] if "kale" in gs else []
    for key in ["chicken", "shrimp", "salmon", "steak", "chickpea"]:
        P, p, ping, cook = WHOLE[key]
        Pn = "Chickpeas" if key == "chickpea" else P
        add(f"{S} Salad with {Pn}", "LD", 25, 4, blurb, greens + extras + [ping] + dress + ["Salt and pepper"],
            [f"Whisk together the {ds} with a pinch of salt for the {dname}.", f"{cook}."] + kale +
            [f"In a large bowl toss the {ge} with most of the dressing.",
             f"Top with the {p} and drizzle with the rest of the dressing."])
    if S == "Strawberry Spinach":
        continue
    for key in ["chicken", "steak", "shrimp", "chickpea"]:
        P, p, ping, cook = WHOLE[key]
        add(f"{S} {P} Wrap", "L", 25, 4, blurb.rstrip(".") + ", rolled up to go.",
            ["4 large flour tortillas"] + greens + extras + [ping] + dress,
            [f"Whisk together the {ds} for the {dname}.", f"{cook}."] + kale +
            [f"Toss the {ge} with the dressing.",
             f"Warm the tortillas, pile the salad and {p} down the centre, fold in the sides and roll up tightly. Cut in half to serve."])

# ---------- K. soups ----------
SOUPS = [
    ("Loaded Baked Potato Soup", "LD", 40, 6, "Everything you love on a baked potato, as soup.",
     ["6 slices bacon, chopped", "1 onion, diced", "3 lb russet potatoes, peeled and cubed", "4 cups chicken broth", "1 cup milk", "1/2 cup sour cream", "1 1/2 cups shredded cheddar cheese", "3 green onions, sliced"],
     ["Cook the bacon until crisp; lift out, leaving 2 tbsp fat.", "Cook the onion in the fat 5 minutes, add the potatoes and broth and simmer 15 to 18 minutes until soft.",
      "Mash about half the potatoes right in the pot, then stir in the milk, sour cream and 1 cup cheddar.", "Serve topped with bacon, remaining cheese and green onions."]),
    ("Italian Wedding Soup", "LD", 40, 6, "Tiny meatballs, greens and pasta in a light broth.",
     ["1 lb ground beef or pork", "1/3 cup breadcrumbs", "1 egg", "1/4 cup grated parmesan", "1 onion, diced", "2 carrots, diced", "8 cups chicken broth", "3/4 cup acini di pepe or orzo", "4 cups spinach"],
     ["Mix the meat, breadcrumbs, egg and parmesan and roll into small marbles.", "Cook the onion and carrots in a little oil 5 minutes, add the broth and bring to a simmer.",
      "Drop in the meatballs and pasta and simmer 10 minutes.", "Stir in the spinach until wilted and season."]),
    ("Creamy Chicken and Wild Rice Soup", "D", 55, 6, "Thick, creamy and deeply comforting.",
     ["1 lb chicken breast", "1 cup wild rice blend", "1 onion, diced", "2 carrots, diced", "2 celery stalks, diced", "4 tbsp butter", "1/3 cup flour", "6 cups chicken broth", "1 cup milk", "1 tsp dried thyme"],
     ["Melt the butter and cook the onion, carrots and celery 6 minutes; stir in the flour 1 minute.", "Whisk in the broth, add the rice, thyme and whole chicken breasts and simmer 35 minutes.",
      "Shred the chicken and return it with the milk.", "Simmer 5 minutes and season."]),
    ("Black Bean Soup", "LD", 35, 6, "Smoky, thick and meat-free.",
     ["3 cans (15 oz) black beans, drained", "1 onion, diced", "1 red bell pepper, diced", "3 cloves garlic, minced", "2 tsp cumin", "1 tsp smoked paprika", "4 cups vegetable broth", "1 lime", "Sour cream and cilantro for topping"],
     ["Cook the onion and pepper in a little oil 6 minutes; add garlic, cumin and paprika for 1 minute.", "Add the beans and broth and simmer 15 minutes.",
      "Blend about half the soup and stir it back in.", "Finish with lime juice and top with sour cream and cilantro."]),
    ("Split Pea Soup with Ham", "D", 90, 6, "Old-fashioned and hearty.",
     ["1 lb dried split peas, rinsed", "1 ham bone or 2 cups diced ham", "1 onion, diced", "2 carrots, diced", "2 celery stalks, diced", "8 cups water or chicken broth", "1 bay leaf"],
     ["Cook the onion, carrots and celery in a little oil 5 minutes.", "Add the peas, ham, liquid and bay leaf and simmer, stirring now and then, 1 hour 15 minutes until thick.",
      "Remove the bone, pull off any meat and return it.", "Season with salt and pepper."]),
    ("Butternut Squash Soup", "LD", 45, 6, "Velvety, sweet and gently spiced.",
     ["1 butternut squash (about 3 lb), peeled and cubed", "1 onion, diced", "1 apple, peeled and diced", "2 tbsp butter", "4 cups vegetable broth", "1/2 tsp cinnamon", "1/2 cup heavy cream"],
     ["Melt the butter and cook the onion 5 minutes.", "Add the squash, apple, broth and cinnamon and simmer 25 minutes until very tender.",
      "Blend until smooth.", "Stir in the cream and season with salt and pepper."]),
    ("Cheeseburger Soup", "D", 40, 6, "A cheeseburger in a bowl.",
     ["1 lb ground beef", "1 onion, diced", "2 carrots, diced", "1 lb potatoes, cubed", "3 cups chicken broth", "3 tbsp butter", "1/4 cup flour", "1 1/2 cups milk", "2 cups shredded cheddar cheese"],
     ["Brown the beef with the onion and drain.", "Add carrots, potatoes and broth and simmer 15 minutes.",
      "In a small pan melt the butter, stir in the flour, then whisk in the milk until thick; stir into the soup.", "Off the heat stir in the cheddar until melted."]),
    ("Zuppa Toscana", "D", 40, 6, "Sausage, potatoes and kale in a creamy broth.",
     ["1 lb Italian sausage", "1 onion, diced", "3 cloves garlic, minced", "1 1/2 lb russet potatoes, thinly sliced", "6 cups chicken broth", "3 cups chopped kale", "1 cup heavy cream", "4 slices bacon, cooked and crumbled"],
     ["Brown the sausage with the onion; add garlic.", "Add the potatoes and broth and simmer 15 minutes until tender.",
      "Stir in the kale and cream and simmer 3 minutes.", "Serve topped with bacon."]),
    ("Egg Drop Soup", "L", 15, 4, "Silky ribbons of egg in a savoury broth.",
     ["6 cups chicken broth", "1 tbsp soy sauce", "1 tsp fresh ginger, grated", "2 tbsp cornstarch", "3 eggs, beaten", "3 green onions, sliced", "1/2 tsp sesame oil"],
     ["Bring the broth, soy sauce and ginger to a simmer.", "Stir the cornstarch into 1/4 cup water and whisk into the broth until slightly thick.",
      "Slowly drizzle in the eggs while stirring gently in one direction.", "Finish with sesame oil and green onions."]),
    ("Chicken Pho", "D", 50, 4, "Fragrant spiced broth with rice noodles and herbs.",
     ["8 cups chicken broth", "1 lb chicken breast", "1 onion, halved", "3-inch piece fresh ginger, sliced", "2 star anise", "1 cinnamon stick", "2 tbsp fish sauce", "8 oz flat rice noodles", "Bean sprouts, basil, lime and jalapeño for serving"],
     ["Char the onion and ginger in a dry pan until blackened in spots.", "Simmer them in the broth with the star anise, cinnamon and whole chicken 25 minutes.",
      "Remove the chicken and shred it; strain the broth and stir in the fish sauce.", "Cook the noodles, divide among bowls, add chicken and ladle over the hot broth. Serve with the herbs and lime."]),
    ("White Chicken Chili", "D", 40, 6, "Creamy chicken chili with white beans and green chiles.",
     ["1 1/2 lb chicken breast", "1 onion, diced", "3 cloves garlic, minced", "2 cans (15 oz) cannellini beans, drained", "1 can (4 oz) diced green chiles", "4 cups chicken broth", "2 tsp cumin", "4 oz cream cheese", "1 cup corn"],
     ["Cook the onion and garlic in a little oil 5 minutes with the cumin.", "Add broth, beans, chiles, corn and whole chicken and simmer 20 minutes.",
      "Shred the chicken and return it.", "Stir in the cream cheese until melted and season."]),
    ("Clam Chowder", "LD", 40, 6, "Creamy New England-style chowder.",
     ["4 slices bacon, chopped", "1 onion, diced", "2 celery stalks, diced", "1 lb potatoes, diced", "3 cans (6.5 oz) chopped clams, juice reserved", "1 cup bottled clam juice", "1/4 cup flour", "2 cups milk", "1 cup heavy cream"],
     ["Cook the bacon until crisp; add onion and celery and cook 5 minutes.", "Stir in the flour, then the reserved clam juice and bottled clam juice; add potatoes and simmer 15 minutes.",
      "Add the milk, cream and clams and heat gently without boiling.", "Season with salt and pepper."]),
    ("Pasta e Fagioli", "D", 40, 6, "Italian bean and pasta soup.",
     ["1/2 lb ground beef or Italian sausage", "1 onion, diced", "2 carrots, diced", "2 celery stalks, diced", "3 cloves garlic, minced", "1 can (28 oz) crushed tomatoes", "6 cups chicken broth", "1 can (15 oz) cannellini beans, drained", "1 cup ditalini pasta", "Parmesan for serving"],
     ["Brown the meat; add onion, carrots and celery and cook 6 minutes, then garlic.", "Add tomatoes and broth and simmer 15 minutes.",
      "Add the beans and pasta and cook 10 minutes until tender.", "Serve with parmesan."]),
    ("Thai Coconut Chicken Soup", "LD", 30, 4, "Tom kha-style soup with lime and mushrooms.",
     ["1 lb chicken breast, thinly sliced", "1 can (14 oz) coconut milk", "4 cups chicken broth", "1 tbsp fresh ginger, sliced", "1 stalk lemongrass, smashed", "8 oz mushrooms, sliced", "2 tbsp fish sauce", "2 limes", "Fresh cilantro"],
     ["Simmer the broth, coconut milk, ginger and lemongrass 10 minutes.", "Add the chicken and mushrooms and simmer 8 minutes until cooked.",
      "Stir in the fish sauce and lime juice; remove the lemongrass.", "Serve with cilantro."]),
    ("Stuffed Pepper Soup", "D", 45, 6, "All the flavour of stuffed peppers, no stuffing required.",
     ["1 lb ground beef", "1 onion, diced", "2 bell peppers, diced", "3 cloves garlic, minced", "1 can (28 oz) diced tomatoes", "1 can (15 oz) tomato sauce", "4 cups beef broth", "1 cup cooked rice", "1 tsp Italian seasoning"],
     ["Brown the beef with the onion and peppers; drain and add garlic.", "Add the tomatoes, tomato sauce, broth and seasoning and simmer 25 minutes.",
      "Stir in the rice and heat through.", "Season with salt and pepper."]),
    ("Roasted Red Pepper Tomato Soup", "LD", 35, 4, "Smooth, smoky and perfect for dunking.",
     ["1 jar (16 oz) roasted red peppers, drained", "1 can (28 oz) crushed tomatoes", "1 onion, diced", "3 cloves garlic, minced", "3 cups vegetable broth", "1 tsp smoked paprika", "1/2 cup heavy cream", "2 tbsp olive oil"],
     ["Cook the onion in the oil 5 minutes, add garlic and paprika 1 minute.", "Add the peppers, tomatoes and broth and simmer 15 minutes.",
      "Blend until smooth.", "Stir in the cream and season."]),
]
for r in SOUPS:
    add(*r)

# ---------- L. burgers ----------
PATTY = {
    "beef": ("", ["1 1/2 lb ground beef (80/20)"], "Shape the beef into 4 patties slightly wider than the buns, press a dimple in each centre and season well. Cook in a hot skillet or on the grill 4 minutes a side for medium."),
    "turkey": ("Turkey ", ["1 1/4 lb ground turkey", "1/4 cup breadcrumbs", "1 tsp garlic powder"], "Mix the turkey, breadcrumbs, garlic powder and salt and shape into 4 patties. Cook in an oiled skillet 5 to 6 minutes a side until 165°F inside."),
    "chicken": ("Chicken ", ["1 1/4 lb ground chicken", "1/4 cup breadcrumbs", "1 tsp onion powder"], "Mix the chicken, breadcrumbs, onion powder and salt and shape into 4 patties (wet hands help). Cook in an oiled skillet 5 to 6 minutes a side until 165°F inside."),
}
BURGER = [
    ("BBQ Bacon {P}Burger", ["1/2 cup BBQ sauce", "8 slices bacon, cooked", "4 slices cheddar cheese", "1/2 cup crispy fried onions"], None, "cheddar", "Smoky BBQ sauce, bacon and crispy onions."),
    ("Mushroom Swiss {P}Burger", ["8 oz mushrooms, sliced", "1 tbsp butter", "4 slices Swiss cheese"], "Cook the mushrooms in the butter 6 to 8 minutes until browned; season.", "Swiss", "Buttery mushrooms under melted Swiss."),
    ("Jalapeño Pepper Jack {P}Burger", ["2 jalapeños, sliced", "4 slices pepper jack cheese", "1 avocado, sliced", "1/4 cup mayonnaise", "1 tsp sriracha"], "Stir the sriracha into the mayonnaise.", "pepper jack", "Spicy and creamy with avocado."),
    ("Hawaiian Teriyaki {P}Burger", ["4 pineapple rings", "1/4 cup teriyaki sauce", "4 slices provolone cheese", "4 leaves lettuce"], "Sear the pineapple rings in a hot pan 2 minutes a side until charred.", "provolone", "Teriyaki glaze and grilled pineapple."),
    ("Blue Cheese and Caramelised Onion {P}Burger", ["2 onions, thinly sliced", "1 tbsp butter", "1/2 cup crumbled blue cheese", "1 cup arugula"], "Cook the onions in the butter over medium-low heat 20 minutes, stirring, until deep golden.", "blue cheese", "Sweet onions and tangy blue cheese."),
    ("Greek Feta {P}Burger", ["1/2 cup crumbled feta", "1/2 cup tzatziki", "1 tomato, sliced", "1/4 red onion, sliced", "1 cup spinach", "1 tsp dried oregano"], "Season the patties with the oregano as well as salt.", None, "Feta, tzatziki and crisp veg."),
    ("Guacamole {P}Burger", ["1 cup guacamole", "4 slices pepper jack cheese", "1 tomato, sliced", "1 cup shredded lettuce"], None, "pepper jack", "Piled high with guacamole."),
]
for pat, tops, prep, cheese, blurb in BURGER:
    for key, (P, ping, cook) in PATTY.items():
        tshort = join([short(t) for t in tops if "butter" not in t and "sriracha" not in t and "oregano" not in t])
        steps = ([prep] if prep else []) + [cook]
        if cheese:
            steps.append(f"Lay the {cheese} on the patties for the last minute and cover the pan to melt.")
        steps.append(f"Toast the buns and build the burgers with {tshort}.")
        add(pat.format(P=P), "LD", 30 if "Caramelised" not in pat else 40, 4, blurb, ping + ["4 hamburger buns"] + tops + ["Salt and pepper"], steps)

# ---------- M. flatbread pizzas ----------
PIZZA = [
    ("BBQ Chicken", "1/3 cup BBQ sauce", ["1 1/2 cups cooked chicken, shredded", "1 1/2 cups shredded mozzarella", "1/4 red onion, thinly sliced"], "Top with fresh cilantro.", "Tangy BBQ sauce and red onion."),
    ("Pepperoni", "1/2 cup pizza sauce", ["1 1/2 cups shredded mozzarella", "24 slices pepperoni", "1/2 tsp dried oregano"], "Sprinkle with red pepper flakes if you like.", "The classic, ready in 15 minutes."),
    ("Sausage and Pepper", "1/2 cup pizza sauce", ["1/2 lb Italian sausage, cooked and crumbled", "1 bell pepper, thinly sliced", "1 1/2 cups shredded mozzarella"], "Finish with grated parmesan.", "Crumbled sausage and sweet peppers."),
    ("Buffalo Chicken", "1/4 cup buffalo sauce mixed with 2 tbsp ranch", ["1 1/2 cups cooked chicken, shredded", "1 1/2 cups shredded mozzarella", "1/4 cup crumbled blue cheese"], "Drizzle with ranch and scatter sliced celery.", "Spicy buffalo chicken and blue cheese."),
    ("Hawaiian", "1/2 cup pizza sauce", ["1 cup diced ham", "1 cup pineapple, diced", "1 1/2 cups shredded mozzarella"], "Serve hot.", "Ham and pineapple, no apologies."),
    ("Mushroom and Goat Cheese", "2 tbsp olive oil and 1 clove garlic, minced", ["8 oz mushrooms, sliced and sauteed", "4 oz goat cheese, crumbled", "1 cup shredded mozzarella"], "Top with fresh thyme or arugula.", "Earthy mushrooms and creamy goat cheese."),
    ("Pesto Chicken", "1/3 cup basil pesto", ["1 1/2 cups cooked chicken, sliced", "1 cup cherry tomatoes, halved", "1 1/2 cups shredded mozzarella"], "Finish with fresh basil.", "Bright pesto with chicken and tomatoes."),
    ("Spinach Garlic White", "2 tbsp olive oil and 2 cloves garlic, minced", ["1/2 cup ricotta cheese", "2 cups spinach", "1 1/2 cups shredded mozzarella", "1/4 cup grated parmesan"], "Sprinkle with red pepper flakes.", "No red sauce, all garlic and cheese."),
    ("Taco", "1/2 cup refried beans", ["1/2 lb ground beef, cooked with 1 tbsp taco seasoning", "1 1/2 cups shredded cheddar cheese"], "Top with shredded lettuce, diced tomato and sour cream.", "Taco night meets pizza night."),
    ("Greek", "1/3 cup hummus", ["1 cup spinach", "1/2 cup kalamata olives", "1/2 cup crumbled feta", "1/2 cup shredded mozzarella", "1/4 red onion, thinly sliced"], "Drizzle with olive oil and lemon.", "Hummus base with feta and olives."),
    ("Veggie Supreme", "1/2 cup pizza sauce", ["1 bell pepper, sliced", "4 oz mushrooms, sliced", "1/4 red onion, sliced", "1/4 cup black olives", "1 1/2 cups shredded mozzarella"], "Finish with dried oregano.", "Loaded with vegetables."),
    ("Meat Lovers", "1/2 cup pizza sauce", ["12 slices pepperoni", "1/4 lb Italian sausage, cooked and crumbled", "4 slices bacon, cooked and crumbled", "1/2 cup diced ham", "1 1/2 cups shredded mozzarella"], "Serve hot.", "Four meats, one flatbread."),
    ("Prosciutto and Arugula", "1/3 cup pizza sauce", ["1 1/2 cups shredded mozzarella", "3 oz prosciutto", "2 cups arugula", "1 lemon"], "After baking, lay on the prosciutto and arugula tossed with lemon juice and olive oil.", "Salty prosciutto and peppery greens."),
    ("Chicken Bacon Ranch", "1/4 cup ranch dressing", ["1 1/2 cups cooked chicken, diced", "4 slices bacon, cooked and crumbled", "1 1/2 cups shredded mozzarella"], "Top with sliced green onions.", "A crowd favourite combo."),
]
for N, sauce, tops, fin, blurb in PIZZA:
    late = [t for t in tops if "arugula" in t or "prosciutto" in t or "lemon" in t]
    on = [t for t in tops if t not in late]
    add(f"{N} Flatbread Pizza", "LD", 20, 2, blurb, ["2 naan or flatbreads", sauce] + tops,
        ["Heat the oven to 425°F and set the flatbreads on a sheet pan.",
         f"Spread the {short(sauce)} over the flatbreads.",
         f"Top with the {join([short(t) for t in on])}.",
         "Bake 10 to 12 minutes until the cheese is bubbling and the edges are crisp.", fin])

# ---------- N. grilled cheese and melts ----------
MELT = [
    ("Apple Cheddar Grilled Cheese", ["4 slices sourdough bread", "4 slices sharp cheddar cheese", "1 apple, thinly sliced", "1 tbsp honey mustard"], "Sharp cheddar with crisp apple."),
    ("Bacon Jalapeño Grilled Cheese", ["4 slices sourdough bread", "4 slices pepper jack cheese", "4 slices bacon, cooked", "1 jalapeño, thinly sliced", "2 tbsp cream cheese"], "Spicy, smoky and gooey."),
    ("Turkey Pesto Melt", ["4 slices ciabatta or sourdough bread", "6 oz sliced turkey", "4 slices provolone cheese", "2 tbsp basil pesto", "1 tomato, sliced"], "Turkey and provolone with pesto."),
    ("Ham and Gruyere Grilled Cheese", ["4 slices sourdough bread", "6 oz sliced ham", "1 cup shredded Gruyere cheese", "1 tbsp Dijon mustard"], "Like a simple croque monsieur."),
    ("Spinach Artichoke Grilled Cheese", ["4 slices sourdough bread", "1 cup shredded mozzarella", "1/2 cup chopped artichoke hearts", "1 cup spinach, wilted", "2 tbsp cream cheese", "2 tbsp grated parmesan"], "The party dip, in sandwich form."),
    ("Pizza Grilled Cheese", ["4 slices sandwich bread", "1 cup shredded mozzarella", "12 slices pepperoni", "1/4 cup marinara sauce", "1/2 tsp Italian seasoning"], "Pepperoni pizza between two slices."),
    ("Buffalo Chicken Melt", ["4 slices sourdough bread", "1 cup cooked chicken, shredded", "2 tbsp buffalo sauce", "4 slices Monterey Jack cheese", "2 tbsp ranch dressing"], "Spicy buffalo chicken and melted jack."),
    ("Patty Melt", ["4 slices rye bread", "1 lb ground beef, shaped into 2 thin oval patties", "1 onion, thinly sliced and caramelised", "4 slices Swiss cheese"], "Diner-style burger on griddled rye."),
    ("Caprese Pesto Grilled Cheese", ["4 slices sourdough bread", "6 oz fresh mozzarella, sliced", "1 tomato, sliced", "2 tbsp basil pesto"], "Mozzarella, tomato and pesto."),
    ("Three Cheese Grilled Cheese with Tomato", ["4 slices sourdough bread", "2 slices cheddar cheese", "2 slices Swiss cheese", "1/2 cup shredded mozzarella", "1 tomato, sliced"], "Extra melty with three cheeses."),
]
for N, ing, blurb in MELT:
    bread, fill = ing[0], ing[1:]
    pre = []
    if "Patty Melt" in N:
        pre = ["Cook the patties in a hot skillet 3 minutes a side; set aside."]
    add(N, "L", 20 if "Patty" not in N else 30, 2, blurb, ing + ["2 tbsp butter, softened"],
        pre + ["Butter one side of each slice of bread.",
               f"Lay 2 slices butter-side down and layer on the {join([short(f) for f in fill])}, then top with the other slices butter-side up.",
               "Cook in a skillet over medium-low heat 3 to 4 minutes a side, pressing gently, until golden and melted.",
               "Rest 1 minute, then slice and serve."])

# ---------- O. skewers ----------
SKP = {
    "chicken": ("Chicken", "1 1/2 lb chicken breast, cut in 1 1/2-inch cubes", "10 to 12 minutes, turning, until cooked through"),
    "steak": ("Steak", "1 1/2 lb sirloin steak, cut in 1 1/2-inch cubes", "8 to 10 minutes, turning, for medium"),
    "shrimp": ("Shrimp", "1 1/2 lb large shrimp, peeled", "2 to 3 minutes a side until pink"),
    "pork": ("Pork", "1 1/2 lb pork tenderloin, cut in 1 1/2-inch cubes", "10 to 12 minutes, turning, until 145°F inside"),
    "tofu": ("Tofu", "2 blocks (14 oz) extra-firm tofu, pressed and cubed", "8 to 10 minutes, turning, until charred"),
}
SKEW = [
    ("Greek Lemon", ["1/4 cup olive oil", "2 lemons", "3 cloves garlic, minced", "2 tsp dried oregano"], ["Pita bread and tzatziki for serving"], "Serve with warm pita and tzatziki.", "Lemony, garlicky and great off the grill."),
    ("Teriyaki", ["1/2 cup teriyaki sauce", "1 tbsp vegetable oil"], ["1 cup pineapple chunks", "Cooked rice for serving"], "Brush with extra teriyaki and serve over rice.", "Sticky teriyaki with pineapple."),
    ("Tandoori-Style", ["1/2 cup plain yogurt", "1 tbsp garam masala", "1 tsp paprika", "1 tsp cumin", "2 cloves garlic, minced", "1 lemon"], ["Naan and cucumber yogurt for serving"], "Serve with naan and a squeeze of lemon.", "Yogurt-marinated with warm spices."),
    ("Chimichurri", ["1 cup fresh parsley, finely chopped", "3 cloves garlic, minced", "1/3 cup olive oil", "2 tbsp red wine vinegar", "1/2 tsp red pepper flakes"], ["Cooked rice or crusty bread for serving"], "Spoon the reserved chimichurri over the skewers.", "Bright, garlicky herb sauce."),
    ("Honey Garlic", ["1/4 cup honey", "1/4 cup soy sauce", "4 cloves garlic, minced", "1 tbsp vegetable oil"], ["Cooked rice for serving"], "Serve over rice with any extra glaze.", "Sweet, savoury and caramelised."),
]
for M, mar, extra, fin, blurb in SKEW:
    for key, (P, ping, ctime) in SKP.items():
        reserve = " Set aside 1/4 of it for serving." if M == "Chimichurri" else ""
        mshort = join([short(m) for m in mar])
        add(f"{M} {P} Skewers", "D", 45, 4, blurb,
            [ping] + mar + ["1 red onion, cut in chunks", "1 bell pepper, cut in chunks", "Wooden or metal skewers"] + extra + ["Salt"],
            [f"Mix the {mshort} with a good pinch of salt to make the marinade.{reserve}",
             f"Toss the {P.lower()} in the marinade and rest at least 20 minutes (soak wooden skewers in water meanwhile).",
             f"Thread the {P.lower()}, onion and pepper onto the skewers.",
             f"Grill or broil on high {ctime}.", fin])

# ---------- P. egg dishes ----------
EGGF = [
    ("Denver", ["1 cup diced ham", "1/2 green bell pepper, diced", "1/2 onion, diced", "1 cup shredded cheddar cheese"], "Cook the ham, pepper and onion in 1 tbsp butter 5 minutes until soft."),
    ("Spinach and Mushroom", ["8 oz mushrooms, sliced", "2 cups spinach", "1 cup shredded Swiss cheese"], "Cook the mushrooms in 1 tbsp butter 6 minutes, then wilt in the spinach."),
    ("Bacon and Cheddar", ["6 slices bacon, cooked and crumbled", "3 green onions, sliced", "1 cup shredded cheddar cheese"], "Crumble the bacon and slice the green onions."),
    ("Sausage and Pepper", ["1/2 lb breakfast sausage", "1 red bell pepper, diced", "1 cup shredded Monterey Jack cheese"], "Brown the sausage with the pepper 7 minutes; drain."),
    ("Tomato Basil Mozzarella", ["1 cup cherry tomatoes, halved", "1/4 cup fresh basil, torn", "1 cup shredded mozzarella"], "Halve the tomatoes and tear the basil."),
    ("Broccoli Cheddar", ["2 cups small broccoli florets", "1/4 onion, diced", "1 cup shredded cheddar cheese"], "Cook the broccoli and onion in 1 tbsp butter with a splash of water, covered, 4 minutes."),
    ("Southwest", ["1 cup black beans, drained", "1 red bell pepper, diced", "1/2 cup corn", "1 cup shredded pepper jack cheese", "1/2 cup salsa"], "Cook the pepper and corn in 1 tbsp butter 4 minutes and stir in the beans."),
    ("Ham and Swiss", ["1 1/2 cups diced ham", "3 green onions, sliced", "1 cup shredded Swiss cheese"], "Warm the ham in 1 tbsp butter 2 minutes."),
    ("Greek Spinach and Feta", ["2 cups spinach", "1/2 cup cherry tomatoes, halved", "1/4 cup kalamata olives, chopped", "3/4 cup crumbled feta"], "Wilt the spinach in 1 tbsp butter and add the tomatoes and olives."),
]
for F, fing, prep in EGGF:
    cheese = next((f for f in fing if any(k in f for k in ("cheese", "feta", "mozzarella"))), None)
    other = [f for f in fing if f is not cheese and "salsa" not in f]
    os_ = join([short(o) for o in other])
    osc = join([short(o) for o in other] + [short(cheese)])
    add(f"{F} Omelette", "LB", 15, 2, f"A fluffy two-person omelette with a {F.lower()} filling.",
        ["5 eggs", "2 tbsp milk", "2 tbsp butter"] + fing + ["Salt and pepper"],
        [prep, "Whisk the eggs with the milk, salt and pepper.",
         "Melt half the remaining butter in a nonstick skillet over medium-low heat, pour in half the eggs and gently push the set edges toward the centre.",
         f"When almost set, scatter half the {osc} over one side, fold over and slide onto a plate.",
         "Repeat with the rest for the second omelette."])
    add(f"{F} Frittata", "LD", 30, 6, f"An easy oven-finished frittata, great hot or cold.",
        ["10 eggs", "1/2 cup milk", "1 tbsp butter"] + fing + ["Salt and pepper"],
        ["Heat the oven to 400°F.", prep.replace("1 tbsp butter", "the butter in a 10-inch oven-safe skillet") if "butter" in prep else prep + " Melt the butter in a 10-inch oven-safe skillet and add them.",
         "Whisk the eggs with the milk, salt and pepper and pour over the filling.",
         f"Cook on the stove 3 minutes until the edges set, then sprinkle with the {short(cheese)}.",
         "Bake 12 to 15 minutes until the centre is just set. Rest 5 minutes and cut into wedges."])
    add(f"{F} Quiche", "LD", 60, 6, f"Silky custard and a {F.lower()} filling in a flaky crust.",
        ["1 refrigerated pie crust", "6 eggs", "1 cup milk or half-and-half"] + fing + ["Salt and pepper"],
        ["Heat the oven to 375°F and fit the crust into a 9-inch pie dish.", prep,
         f"Scatter the {osc} into the crust.",
         "Whisk the eggs with the milk, salt and pepper and pour over the filling.",
         "Bake 35 to 40 minutes until the centre barely jiggles. Rest 10 minutes before slicing."])
    add(f"{F} Breakfast Burritos", "LB", 25, 4, f"Soft scrambled eggs with a {F.lower()} filling, wrapped to go.",
        ["8 eggs", "4 large flour tortillas", "1 tbsp butter", "1/2 cup salsa"] + fing + ["Salt and pepper"],
        [prep, "Whisk the eggs with salt and pepper and softly scramble in the butter over medium-low heat.",
         "Warm the tortillas.",
         f"Fill each with eggs, the {os_}, {short(cheese)} and a spoonful of salsa.",
         "Fold in the sides and roll up. Toast seam-side down in a skillet 1 to 2 minutes a side to seal."])

# ---------- Q. stuffed potatoes ----------
SPOT = [
    ("Broccoli Cheddar", "russet", ["2 cups broccoli florets, steamed and chopped", "1 1/2 cups shredded cheddar cheese", "1/2 cup sour cream"], "Creamy broccoli and cheddar in a crisp skin."),
    ("Chili Cheese", "russet", ["2 cups beef or turkey chili, warmed", "1 cup shredded cheddar cheese", "3 green onions, sliced"], "A hearty spud loaded with chili."),
    ("BBQ Chicken", "russet", ["2 cups cooked chicken, shredded", "1/2 cup BBQ sauce", "1 cup shredded cheddar cheese", "3 green onions, sliced"], "Saucy BBQ chicken piled high."),
    ("Taco", "russet", ["1 lb ground beef, cooked with 2 tbsp taco seasoning", "1 cup shredded cheddar cheese", "1/2 cup salsa", "1/2 cup sour cream"], "Taco night on a baked potato."),
    ("Buffalo Chicken", "russet", ["2 cups cooked chicken, shredded", "1/3 cup buffalo sauce", "1/4 cup ranch dressing", "1/4 cup crumbled blue cheese"], "Spicy buffalo chicken with ranch."),
    ("Chicken Bacon Ranch", "russet", ["2 cups cooked chicken, diced", "6 slices bacon, cooked and crumbled", "1/3 cup ranch dressing", "1 cup shredded cheddar cheese"], "Chicken, bacon and ranch in one bite."),
    ("Black Bean Southwest", "sweet", ["1 can (15 oz) black beans, drained", "1 cup corn", "1 avocado, diced", "1/2 cup salsa", "1/2 cup crumbled cotija"], "Sweet potatoes stuffed with black beans and corn."),
    ("Greek Chickpea", "sweet", ["1 can (15 oz) chickpeas, drained", "1 cucumber, diced", "1 cup cherry tomatoes, halved", "1/2 cup crumbled feta", "1/3 cup hummus"], "Sweet potatoes with a fresh Greek topping."),
]
for N, kind, tops, blurb in SPOT:
    pot = "4 large russet potatoes" if kind == "russet" else "4 medium sweet potatoes"
    noun = "potatoes" if kind == "russet" else "sweet potatoes"
    t = 60 if kind == "russet" else 50
    add(f"{N} Stuffed {'Potatoes' if kind == 'russet' else 'Sweet Potatoes'}", "LD", t + 10, 4, blurb,
        [pot, "1 tbsp olive oil", "2 tbsp butter"] + tops + ["Salt and pepper"],
        ["Heat the oven to 425°F. Prick the potatoes with a fork, rub with oil and salt and set on a lined sheet pan.",
         f"Bake {t - 10} to {t} minutes until a knife slides in easily.",
         f"Split the {noun} open, fluff the insides with butter, salt and pepper.",
         f"Fill with the {join([short(x) for x in tops])}.",
         "Return to the oven 5 minutes if there's cheese to melt, then serve."])

# ---------- R. one-pan rice and skillets ----------
ONEPAN = [
    ("Cheesy Chicken Broccoli Rice", "D", 40, 4, "One-pot comfort food the whole family likes.",
     ["1 lb chicken breast, diced", "1 cup long-grain rice", "1 onion, diced", "2 1/2 cups chicken broth", "2 cups broccoli florets", "1 1/2 cups shredded cheddar cheese", "1 tbsp olive oil"],
     ["Brown the chicken in the oil 5 minutes; add the onion for 3 minutes.", "Stir in the rice and broth, bring to a boil, cover and simmer 15 minutes.",
      "Lay the broccoli on top, cover and cook 5 more minutes.", "Stir in the cheddar until melted and season."]),
    ("Spanish Chorizo Rice", "D", 40, 4, "Smoky paprika rice with chorizo and peas.",
     ["8 oz dried Spanish chorizo, sliced", "1 onion, diced", "1 red bell pepper, diced", "3 cloves garlic, minced", "1 1/2 cups long-grain rice", "1 tsp smoked paprika", "1 can (14 oz) diced tomatoes", "2 1/2 cups chicken broth", "1 cup frozen peas"],
     ["Crisp the chorizo in a large skillet; add onion, pepper and garlic and cook 5 minutes.", "Stir in the rice and paprika for 1 minute, then the tomatoes and broth.",
      "Cover and simmer 18 minutes.", "Scatter over the peas, cover 3 minutes more and fluff."]),
    ("Greek Chicken and Orzo", "D", 35, 4, "Lemony one-pan orzo with chicken and feta.",
     ["1 1/2 lb chicken thighs, cut in pieces", "1 cup orzo", "2 1/2 cups chicken broth", "1 lemon", "2 tsp dried oregano", "2 cups spinach", "1/2 cup crumbled feta", "1/4 cup kalamata olives", "1 tbsp olive oil"],
     ["Season the chicken with oregano, salt and pepper and brown in the oil 6 minutes.", "Add the orzo, broth and lemon zest; cover and simmer 12 minutes, stirring once.",
      "Stir in the spinach and lemon juice.", "Top with feta and olives."]),
    ("Cajun Sausage and Rice Skillet", "D", 35, 4, "Spicy, smoky and all in one pan.",
     ["12 oz smoked andouille sausage, sliced", "1 onion, diced", "1 green bell pepper, diced", "2 celery stalks, diced", "1 cup long-grain rice", "2 tsp Cajun seasoning", "1 can (14 oz) diced tomatoes", "2 cups chicken broth"],
     ["Brown the sausage; add the onion, pepper and celery and cook 5 minutes.", "Stir in the rice and Cajun seasoning for 1 minute.",
      "Add tomatoes and broth, cover and simmer 18 to 20 minutes.", "Fluff and serve with hot sauce."]),
    ("Cheesy Taco Rice Skillet", "D", 35, 4, "Taco flavour, one pan, lots of cheese.",
     ["1 lb ground beef", "2 tbsp taco seasoning", "1 cup long-grain rice", "1 can (15 oz) black beans, drained", "1 cup corn", "1 cup salsa", "2 cups beef broth", "1 1/2 cups shredded cheddar cheese"],
     ["Brown the beef and drain; stir in the taco seasoning.", "Add the rice, beans, corn, salsa and broth; cover and simmer 18 minutes.",
      "Sprinkle with cheese, cover 2 minutes to melt.", "Top with sour cream, tomato or green onions."]),
    ("Lemon Garlic Shrimp and Rice", "D", 30, 4, "Light, buttery and done in half an hour.",
     ["1 lb shrimp, peeled", "1 cup long-grain rice", "2 cups chicken broth", "4 cloves garlic, minced", "3 tbsp butter", "1 lemon", "2 cups spinach", "2 tbsp fresh parsley, chopped"],
     ["Melt 1 tbsp butter, add the rice and garlic and toast 1 minute.", "Add the broth and lemon zest, cover and simmer 15 minutes.",
      "Nestle in the shrimp and spinach, cover and cook 5 minutes until the shrimp are pink.", "Stir in the remaining butter, lemon juice and parsley."]),
]
for r in ONEPAN:
    add(*r)

# ---------- extra classics ----------
CLASSIC = [
    ("Spaghetti Carbonara", "D", 25, 4, "Silky egg and cheese sauce with crispy bacon.",
     ["1 lb spaghetti", "6 oz pancetta or bacon, diced", "3 eggs", "1 cup grated parmesan or pecorino", "2 cloves garlic, minced", "Black pepper"],
     ["Cook the spaghetti, saving 1 cup pasta water.", "Crisp the pancetta in a large skillet; add garlic for 30 seconds and turn off the heat.",
      "Whisk the eggs with the cheese and lots of black pepper.", "Toss the hot pasta in the skillet, then off the heat stir in the egg mixture with splashes of pasta water until creamy, not scrambled."]),
    ("Spaghetti and Meatballs", "D", 50, 4, "Tender meatballs simmered in marinara.",
     ["1 lb spaghetti", "1 lb ground beef", "1/2 cup breadcrumbs", "1/4 cup milk", "1 egg", "1/2 cup grated parmesan", "2 cloves garlic, minced", "1 jar (24 oz) marinara sauce", "Fresh basil"],
     ["Soak the breadcrumbs in the milk, then mix with the beef, egg, parmesan, garlic and salt; roll into 16 balls.", "Brown the meatballs in a little oil in a large pan.",
      "Pour in the marinara, cover and simmer 20 minutes.", "Cook the spaghetti and serve topped with meatballs, sauce and basil."]),
    ("Cacio e Pepe", "LD", 20, 2, "Three ingredients, very glossy, very good.",
     ["8 oz spaghetti", "1 cup finely grated pecorino romano", "2 tsp freshly cracked black pepper", "1 tbsp butter"],
     ["Cook the spaghetti in less water than usual so it gets starchy; save 1 cup water.", "Toast the pepper in the butter in a large skillet 1 minute.",
      "Add the pasta and 1/2 cup pasta water and toss.", "Off the heat, add the cheese a handful at a time, tossing with more water until creamy."]),
    ("Spaghetti Puttanesca", "D", 25, 4, "Briny olives, capers and anchovy in tomato sauce.",
     ["1 lb spaghetti", "3 tbsp olive oil", "4 cloves garlic, minced", "4 anchovy fillets", "1/4 tsp red pepper flakes", "1 can (28 oz) crushed tomatoes", "1/2 cup kalamata olives, chopped", "2 tbsp capers"],
     ["Warm the oil and cook the garlic, anchovies and pepper flakes until the anchovies melt.", "Add the tomatoes, olives and capers and simmer 12 minutes.",
      "Cook the spaghetti.", "Toss together with a splash of pasta water."]),
    ("Classic Lasagna", "D", 90, 8, "Layers of meat sauce, ricotta and mozzarella.",
     ["12 lasagna noodles", "1 lb ground beef", "1/2 lb Italian sausage", "1 onion, diced", "1 jar (24 oz) marinara sauce", "15 oz ricotta cheese", "1 egg", "3 cups shredded mozzarella", "3/4 cup grated parmesan", "1 tsp Italian seasoning"],
     ["Heat the oven to 375°F and cook the noodles.", "Brown the beef, sausage and onion; drain and stir in the marinara.",
      "Mix the ricotta, egg, 1/2 cup parmesan and Italian seasoning.", "Layer sauce, noodles, ricotta and mozzarella three times, ending with sauce, mozzarella and parmesan.",
      "Cover with foil and bake 25 minutes, uncover and bake 20 more. Rest 15 minutes before cutting."]),
    ("Chicken Piccata", "D", 30, 4, "Lemon, butter and capers over crisp chicken.",
     ["4 thin chicken cutlets", "1/2 cup flour", "3 tbsp olive oil", "4 tbsp butter", "1/2 cup chicken broth", "2 lemons", "2 tbsp capers", "2 tbsp fresh parsley, chopped"],
     ["Season and dredge the chicken in flour.", "Cook in the oil 3 to 4 minutes a side until golden; set aside.",
      "Add the broth, lemon juice and capers to the pan and simmer 3 minutes, then swirl in the butter.", "Return the chicken, spoon over the sauce and finish with parsley."]),
    ("Pork Schnitzel", "D", 30, 4, "Thin, crisp breaded pork with lemon.",
     ["4 boneless pork chops, pounded 1/4 inch thin", "1/2 cup flour", "2 eggs, beaten", "1 1/2 cups panko breadcrumbs", "1/2 cup vegetable oil", "1 lemon"],
     ["Season the pork and dredge in flour, egg, then panko.", "Fry in the hot oil 2 to 3 minutes a side until deep golden.",
      "Drain on a rack and sprinkle with salt.", "Serve with lemon wedges."]),
    ("Baked Cod with Lemon and Herbs", "D", 25, 4, "Flaky, light and almost no effort.",
     ["4 cod fillets", "3 tbsp butter, melted", "2 cloves garlic, minced", "1 lemon", "1/3 cup panko breadcrumbs", "2 tbsp fresh parsley, chopped"],
     ["Heat the oven to 400°F and set the fish in a baking dish.", "Mix the butter, garlic, lemon zest and juice; pour over the fish.",
      "Top with panko and parsley.", "Bake 12 to 15 minutes until the fish flakes."]),
    ("Chicken Katsu", "D", 30, 4, "Crispy panko chicken with tangy katsu sauce.",
     ["4 thin chicken cutlets", "1/2 cup flour", "2 eggs, beaten", "1 1/2 cups panko breadcrumbs", "1/2 cup vegetable oil", "1/4 cup ketchup", "2 tbsp Worcestershire sauce", "1 tbsp soy sauce", "2 cups shredded cabbage", "Cooked rice for serving"],
     ["Stir the ketchup, Worcestershire and soy sauce together for the katsu sauce.", "Dredge the chicken in flour, egg, then panko.",
      "Fry in the oil 3 to 4 minutes a side until golden and cooked through.", "Slice and serve with rice, cabbage and the sauce."]),
    ("Beef Bulgogi", "D", 30, 4, "Sweet-savoury Korean grilled beef.",
     ["1 1/2 lb ribeye or sirloin, very thinly sliced", "1/3 cup soy sauce", "2 tbsp brown sugar", "1/2 Asian pear or apple, grated", "3 cloves garlic, minced", "1 tbsp sesame oil", "3 green onions, sliced", "Cooked rice for serving"],
     ["Mix the soy sauce, sugar, pear, garlic and sesame oil and toss with the beef; rest 20 minutes.", "Cook in a very hot skillet in batches 2 to 3 minutes until caramelised.",
      "Top with green onions.", "Serve with rice and lettuce leaves for wrapping."]),
    ("Chicken Souvlaki Pitas", "LD", 35, 4, "Lemon-oregano chicken in pita with tzatziki.",
     ["1 1/2 lb chicken thighs, cubed", "3 tbsp olive oil", "2 lemons", "3 cloves garlic, minced", "2 tsp dried oregano", "4 pita breads", "1/2 cup tzatziki", "1 tomato, sliced", "1/4 red onion, sliced"],
     ["Marinate the chicken in oil, lemon juice, garlic, oregano and salt 15 minutes.", "Cook in a hot skillet or on skewers 10 minutes until charred and cooked through.",
      "Warm the pitas.", "Fill with chicken, tzatziki, tomato and onion."]),
    ("Croque Monsieur", "L", 25, 2, "French ham and cheese sandwich with a bechamel top.",
     ["4 slices bread", "4 oz sliced ham", "1 cup shredded Gruyere cheese", "1 tbsp butter", "1 tbsp flour", "1/2 cup milk", "1 tsp Dijon mustard"],
     ["Melt the butter, stir in the flour, then whisk in the milk until thick for a quick bechamel.", "Spread mustard on 2 slices of bread, add ham and half the cheese, and top with the other slices.",
      "Spread the bechamel on top and sprinkle with the remaining cheese.", "Bake at 425°F for 8 minutes, then broil 2 minutes until bubbling."]),
    ("Banh Mi Sandwich", "L", 30, 4, "Pork, quick pickles, herbs and spicy mayo on a baguette.",
     ["1 lb pork tenderloin, sliced thin", "2 tbsp soy sauce", "1 tbsp brown sugar", "1 carrot, cut in matchsticks", "1/2 daikon radish or cucumber, cut in matchsticks", "1/2 cup rice vinegar", "1 tbsp sugar", "1/4 cup mayonnaise", "1 tbsp sriracha", "1 baguette, cut in 4", "Fresh cilantro", "1 jalapeño, sliced"],
     ["Soak the carrot and radish in the vinegar, sugar and a pinch of salt for 20 minutes.", "Toss the pork with soy sauce and brown sugar and sear 4 to 5 minutes until cooked.",
      "Mix the mayonnaise and sriracha.", "Split the baguette, spread with spicy mayo and fill with pork, drained pickles, cilantro and jalapeño."]),
    ("Reuben Sandwich", "L", 15, 2, "Corned beef, Swiss and sauerkraut on rye.",
     ["4 slices rye bread", "8 oz sliced corned beef", "4 slices Swiss cheese", "1/2 cup sauerkraut, drained", "1/4 cup Thousand Island dressing", "2 tbsp butter"],
     ["Spread dressing on one side of each slice of bread.", "Layer corned beef, sauerkraut and Swiss between the slices.",
      "Butter the outsides.", "Cook in a skillet over medium heat 4 minutes a side until crisp and melted."]),
    ("Cuban Sandwich", "L", 20, 2, "Pressed pork, ham, Swiss, pickles and mustard.",
     ["2 sub rolls", "6 oz sliced roast pork", "4 oz sliced ham", "4 slices Swiss cheese", "8 dill pickle slices", "2 tbsp yellow mustard", "1 tbsp butter"],
     ["Spread mustard inside the rolls.", "Layer ham, pork, Swiss and pickles.",
      "Butter the outsides.", "Press in a hot skillet under a heavy pan 3 to 4 minutes a side until flat, crisp and melted."]),
    ("French Dip Sandwiches", "LD", 20, 4, "Roast beef and provolone with hot au jus for dipping.",
     ["1 lb thinly sliced roast beef", "4 hoagie rolls", "4 slices provolone cheese", "2 cups beef broth", "1 tbsp Worcestershire sauce", "1 tbsp butter", "1/2 onion, thinly sliced"],
     ["Cook the onion in the butter until soft, then add the broth and Worcestershire and simmer 5 minutes.", "Warm the beef in the broth 1 minute.",
      "Pile the beef into the rolls with provolone and toast open-faced under the broiler until melted.", "Serve with cups of the hot jus for dipping."]),
    ("Tuna Nicoise Salad", "L", 30, 4, "French composed salad with potatoes, beans and egg.",
     ["2 cans (5 oz) tuna in oil, drained", "1 lb baby potatoes", "1/2 lb green beans", "4 eggs", "1 cup cherry tomatoes, halved", "1/2 cup olives", "6 cups mixed greens", "1/4 cup olive oil", "2 tbsp red wine vinegar", "1 tsp Dijon mustard"],
     ["Boil the potatoes 12 minutes, adding green beans for the last 3; drain.", "Boil the eggs 9 minutes, cool and halve.",
      "Whisk the oil, vinegar, mustard, salt and pepper.", "Arrange greens, potatoes, beans, eggs, tomatoes, olives and tuna and drizzle with dressing."]),
    ("Chicken Satay with Peanut Sauce", "D", 40, 4, "Grilled chicken skewers with a rich peanut dip.",
     ["1 1/2 lb chicken thighs, cut in strips", "1/2 cup coconut milk", "1 tbsp curry powder", "1 tbsp brown sugar", "1/3 cup peanut butter", "1 tbsp soy sauce", "1 lime", "Wooden skewers", "Cooked rice for serving"],
     ["Marinate the chicken in half the coconut milk, curry powder, sugar and salt 20 minutes.", "Thread onto soaked skewers and grill or broil 4 minutes a side.",
      "Whisk the peanut butter, remaining coconut milk, soy sauce and lime juice over low heat until smooth.", "Serve the skewers with peanut sauce and rice."]),
    ("Mapo Tofu", "D", 25, 4, "Silky tofu in a spicy, savoury pork sauce.",
     ["14 oz soft or medium tofu, cubed", "1/2 lb ground pork", "2 tbsp chili bean paste (doubanjiang)", "3 cloves garlic, minced", "1 tbsp fresh ginger, grated", "1 cup chicken broth", "1 tbsp soy sauce", "1 tbsp cornstarch", "3 green onions, sliced", "Cooked rice for serving"],
     ["Brown the pork; add garlic, ginger and chili bean paste and cook 1 minute.", "Add broth and soy sauce and bring to a simmer.",
      "Slide in the tofu and simmer 5 minutes; thicken with the cornstarch mixed in 2 tbsp water.", "Top with green onions and serve over rice."]),
    ("Arroz con Pollo", "D", 55, 6, "Latin chicken and rice cooked together in one pot.",
     ["2 lb bone-in chicken thighs", "1 onion, diced", "1 green bell pepper, diced", "3 cloves garlic, minced", "1 1/2 cups long-grain rice", "1 tsp cumin", "1 tsp turmeric or sazon", "1 can (8 oz) tomato sauce", "2 1/2 cups chicken broth", "1 cup frozen peas"],
     ["Season and brown the chicken in a little oil; set aside.", "Cook the onion, pepper and garlic 5 minutes, then stir in the rice, cumin and turmeric.",
      "Add tomato sauce and broth, nestle in the chicken, cover and simmer 25 minutes.", "Scatter the peas over, cover 5 minutes more and fluff."]),
    ("Chicken Shawarma Wraps", "L", 35, 4, "Spiced chicken, garlic sauce and pickles in flatbread.",
     ["1 1/2 lb chicken thighs", "2 tsp cumin", "1 tsp paprika", "1/2 tsp turmeric", "1/2 tsp cinnamon", "2 tbsp olive oil", "1 lemon", "4 large flatbreads", "1/2 cup plain Greek yogurt", "1 clove garlic, minced", "1 tomato, diced", "Pickles"],
     ["Rub the chicken with spices, oil, lemon juice and salt.", "Cook in a hot skillet 5 to 6 minutes a side; rest and slice.",
      "Stir the yogurt with garlic and salt.", "Fill flatbreads with chicken, garlic sauce, tomato and pickles and roll up."]),
    ("Shrimp Po' Boy", "L", 30, 4, "Crispy shrimp and remoulade on a soft roll.",
     ["1 lb shrimp, peeled", "1/2 cup flour", "1/2 cup cornmeal", "1 tbsp Cajun seasoning", "1/2 cup buttermilk", "1/2 cup vegetable oil", "4 sub rolls", "1/3 cup mayonnaise", "1 tbsp Dijon mustard", "1 tsp hot sauce", "Shredded lettuce and sliced tomato"],
     ["Mix the mayonnaise, mustard and hot sauce for the remoulade.", "Dip the shrimp in buttermilk, then in flour, cornmeal and Cajun seasoning.",
      "Fry in the oil 1 to 2 minutes a side until golden.", "Fill the rolls with remoulade, lettuce, tomato and shrimp."]),
]
for r in CLASSIC:
    add(*r)

(HERE / "recipes.js").write_text(
    "// Generated by build_recipes.py. Each entry: [name, meal (L/D/B), minutes, serves, blurb, ingredients, steps]\n"
    "window.MORE=" + json.dumps(OUT, ensure_ascii=False, separators=(",", ":")).replace("],[", "],\n[") + ";\n")
print(f"{len(OUT)} new recipes; total with index.html: {len(OUT) + len(EXISTING)}")
