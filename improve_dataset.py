import pandas as pd
import re
df = pd.read_csv("data/cleaned_recipes.csv")
REMOVE_WORDS = {
    "fresh",
    "large",
    "small",
    "medium",
    "extra",
    "finely",
    "roughly",
    "thinly",
    "thickly",
    "chopped",
    "diced",
    "sliced",
    "minced",
    "optional",
    "taste",
    "serving",
    "to",
    "and",
    "or",
    "cups",
    "cup",
    "tablespoon",
    "tablespoons",
    "tbsp",
    "teaspoon",
    "teaspoons",
    "tsp",
    "grams",
    "gram",
    "g",
    "kg",
    "ml",
    "oz",
    "ounces",
    "ounce",
    "pound",
    "pounds",
    "lb",
    "lbs"
}

SYNONYMS = {
    "onions":"onion",
    "red onion":"onion",
    "white onion":"onion",

    "tomatoes":"tomato",
    "roma tomatoes":"tomato",
    "cherry tomatoes":"tomato",

    "potatoes":"potato",

    "garlic cloves":"garlic",
    "clove garlic":"garlic",

    "spring onions":"spring onion",
    "green onions":"spring onion",
    "scallions":"spring onion",

    "capsicum":"bell pepper",
    "capsicums":"bell pepper",

    "bell peppers":"bell pepper",

    "boneless chicken breast":"chicken",
    "chicken breast":"chicken",
    "skinless chicken breast":"chicken",

    "olive oils":"olive oil",

    "cilantro":"coriander",

    "ground black pepper":"black pepper"
}

#CLEANING ONE INGREDIENT
def clean_ingredient(text):

    text = str(text).lower()

    text = re.sub(r"\([^)]*\)", "", text)

    text = re.sub(r"\d+", "", text)

    text = re.sub(r"[^a-zA-Z\s]", " ", text)

    words = []

    for word in text.split():

        if word in REMOVE_WORDS:
            continue

        words.append(word)

    cleaned = " ".join(words)

    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    if cleaned.endswith("ies"):
        cleaned = cleaned[:-3] + "y"

    elif cleaned.endswith("es"):
        cleaned = cleaned[:-2]

    elif cleaned.endswith("s") and len(cleaned) > 3:
        cleaned = cleaned[:-1]

    if cleaned in SYNONYMS:
        cleaned = SYNONYMS[cleaned]

    return cleaned

#HERE CLEANING COLUMN
new_cleaned = []

for row in df["ingredients"]:

    ingredient_list = []

    for ingredient in str(row).split(","):

        ingredient = clean_ingredient(ingredient)

        if ingredient != "":
            ingredient_list.append(ingredient)

    ingredient_list = sorted(set(ingredient_list))

    new_cleaned.append(",".join(ingredient_list))

df["cleaned_ingredients"] = new_cleaned

df = df.drop_duplicates(
    subset=["recipe_name", "cleaned_ingredients"]
)

# -----------------------------
# Save
# -----------------------------
df.to_csv(
    "data/cleaned_recipes.csv",
    index=False
)

print("Dataset improved successfully!")
print("Recipes:", len(df))