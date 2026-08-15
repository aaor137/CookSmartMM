import pandas as pd
import re


INPUT_FILE = "data/recipe.csv"
OUTPUT_FILE = "data/recipe.csv"


# =========================================================
# LOAD DATASET
# =========================================================

df = pd.read_csv(INPUT_FILE)

original_count = len(df)

print("=" * 50)
print("COOKSMARTMM DATASET CLEANING")
print("=" * 50)

print("Original rows:", original_count)
print("Columns:", df.columns.tolist())


# =========================================================
# 1. REMOVE COMPLETELY EMPTY ROWS
# =========================================================

df = df.dropna(how="all")


# =========================================================
# 2. CLEAN RECIPE TITLES
# =========================================================

df["Title"] = (
    df["Title"]
    .fillna("")
    .astype(str)
    .str.strip()
)

# Remove recipes without titles
df = df[df["Title"] != ""]


# =========================================================
# 3. CLEAN ORIGINAL INGREDIENT TEXT
# =========================================================

df["Ingredients"] = (
    df["Ingredients"]
    .fillna("")
    .astype(str)
    .str.strip()
)

# Recipes without ingredients are not useful
df = df[df["Ingredients"] != ""]


# =========================================================
# 4. CLEAN INSTRUCTIONS
# =========================================================

df["Instructions"] = (
    df["Instructions"]
    .fillna("")
    .astype(str)
    .str.strip()
)


# =========================================================
# 5. CLEAN IMAGE NAME
# =========================================================

df["Image_Name"] = (
    df["Image_Name"]
    .fillna("")
    .astype(str)
    .str.strip()
)


# =========================================================
# 6. CLEAN INGREDIENTS FOR MACHINE LEARNING
# =========================================================

def clean_ingredients(text):

    if pd.isna(text):
        return ""

    text = str(text).lower()

    # Remove brackets and quotation marks
    text = text.replace("[", " ")
    text = text.replace("]", " ")
    text = text.replace("'", " ")
    text = text.replace('"', " ")

    # Keep ingredient words separated
    text = text.replace(",", " ")

    # Remove numbers
    text = re.sub(
        r"\d+",
        " ",
        text
    )

    # Remove punctuation/symbols but preserve letters
    text = re.sub(
        r"[^a-zA-Z\s]",
        " ",
        text
    )

    # Remove unnecessary whitespace
    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


df["Cleaned_Ingredients"] = (
    df["Cleaned_Ingredients"]
    .fillna("")
    .apply(clean_ingredients)
)


# =========================================================
# 7. IF CLEANED INGREDIENTS ARE EMPTY,
#    BUILD THEM FROM ORIGINAL INGREDIENTS
# =========================================================

empty_mask = (
    df["Cleaned_Ingredients"]
    .str.strip()
    .eq("")
)

df.loc[
    empty_mask,
    "Cleaned_Ingredients"
] = (
    df.loc[
        empty_mask,
        "Ingredients"
    ]
    .apply(clean_ingredients)
)


# =========================================================
# 8. REMOVE RECIPES THAT STILL HAVE NO USABLE INGREDIENTS
# =========================================================

df = df[
    df["Cleaned_Ingredients"].str.strip() != ""
]


# =========================================================
# 9. REMOVE DUPLICATE RECIPES
# =========================================================

before_duplicates = len(df)

df = df.drop_duplicates(
    subset=["Title"],
    keep="first"
)

duplicates_removed = (
    before_duplicates - len(df)
)


# =========================================================
# 10. RESET INDEX
# =========================================================

df = df.reset_index(drop=True)


# =========================================================
# 11. SAVE
# =========================================================

df.to_csv(
    OUTPUT_FILE,
    index=False
)


# =========================================================
# RESULTS
# =========================================================

print()
print("=" * 50)
print("CLEANING COMPLETE")
print("=" * 50)

print("Original rows:", original_count)
print("Final rows:", len(df))
print("Total removed:", original_count - len(df))
print("Duplicates removed:", duplicates_removed)

print()
print("Saved to:")
print(OUTPUT_FILE)