import pandas as pd
import re


# ============================================================
# 1. Load the original recipe dataset
# ============================================================

df = pd.read_csv("data/recipes.csv")

print("Original dataset shape:", df.shape)
print("Columns in dataset:")
print(df.columns)


# ============================================================
# 2. Keep only the useful columns for CookSmartMM
# ============================================================

columns_needed = [
    "recipe_name",
    "ingredients",
    "directions",
    "rating",
    "url",
    "cuisine_path",
    "img_src",
    "prep_time",
    "cook_time",
    "total_time",
    "servings"
]

df = df[columns_needed]

print("Dataset shape after selecting useful columns:", df.shape)


# ============================================================
# 3. Remove rows with missing important values
# ============================================================

df = df.dropna(subset=["recipe_name", "ingredients", "directions"])

print("Dataset shape after removing missing important rows:", df.shape)


# ============================================================
# 4. Fill missing optional values
# ============================================================

df["prep_time"] = df["prep_time"].fillna("Not available")
df["cook_time"] = df["cook_time"].fillna("Not available")
df["total_time"] = df["total_time"].fillna("Not available")
df["servings"] = df["servings"].fillna("Not available")
df["rating"] = df["rating"].fillna("Not available")
df["cuisine_path"] = df["cuisine_path"].fillna("Not available")
df["img_src"] = df["img_src"].fillna("")
df["url"] = df["url"].fillna("")


# ============================================================
# 5. Remove duplicated recipes
# ============================================================

df = df.drop_duplicates(subset=["recipe_name", "ingredients"])

print("Dataset shape after removing duplicates:", df.shape)


# ============================================================
# 6. Clean text function
# ============================================================

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-zA-Z0-9,\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# ============================================================
# 7. Clean important text columns
# ============================================================

df["cleaned_ingredients"] = df["ingredients"].apply(clean_text)
df["cleaned_recipe_name"] = df["recipe_name"].apply(clean_text)
df["cleaned_directions"] = df["directions"].apply(clean_text)


# ============================================================
# 8. Create a simple recipe_id column
# ============================================================

df = df.reset_index(drop=True)
df["recipe_id"] = df.index + 1


# ============================================================
# 9. Reorder columns
# ============================================================

df = df[
    [
        "recipe_id",
        "recipe_name",
        "cleaned_recipe_name",
        "ingredients",
        "cleaned_ingredients",
        "directions",
        "cleaned_directions",
        "rating",
        "prep_time",
        "cook_time",
        "total_time",
        "servings",
        "cuisine_path",
        "url",
        "img_src"
    ]
]


# ============================================================
# 10. Save the cleaned dataset
# ============================================================

df.to_csv("data/cleaned_recipes.csv", index=False)

print("Preprocessing completed successfully.")
print("Cleaned dataset saved as data/cleaned_recipes.csv")
print("Final dataset shape:", df.shape)