import pandas as pd
import re


def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-zA-Z0-9,\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


file_path = "data/cleaned_recipes.csv"
df = pd.read_csv(file_path)

new_recipes = [
    {
        "recipe_name": "Myanmar Tea Leaf Salad",
        "ingredients": "fermented tea leaves, cabbage, tomato, garlic, roasted peanuts, sesame seeds, fried beans, dried shrimp, lime juice, fish sauce, oil",
        "directions": "Mix fermented tea leaves with shredded cabbage, sliced tomato, garlic, roasted peanuts, sesame seeds, fried beans, dried shrimp, lime juice, fish sauce and oil. Toss well and serve fresh.",
        "rating": 4.8,
        "prep_time": "15 mins",
        "cook_time": "0 mins",
        "total_time": "15 mins",
        "servings": "2 servings",
        "cuisine_path": "Myanmar",
        "url": "",
        "img_src": ""
    },
    {
        "recipe_name": "Mohinga",
        "ingredients": "rice noodles, fish, onion, garlic, lemongrass, ginger, banana stem, chickpea flour, fish sauce, turmeric, oil",
        "directions": "Cook fish with lemongrass, onion, garlic and ginger. Prepare a thick soup with chickpea flour, banana stem, fish sauce and turmeric. Serve with rice noodles.",
        "rating": 4.9,
        "prep_time": "25 mins",
        "cook_time": "45 mins",
        "total_time": "1 hr 10 mins",
        "servings": "4 servings",
        "cuisine_path": "Myanmar",
        "url": "",
        "img_src": ""
    },
    {
        "recipe_name": "Shan Noodles",
        "ingredients": "rice noodles, chicken, tomato, garlic, onion, soy sauce, peanuts, chili oil, spring onion, coriander",
        "directions": "Cook chicken with tomato, garlic, onion and soy sauce. Serve over rice noodles with peanuts, chili oil, spring onion and coriander.",
        "rating": 4.7,
        "prep_time": "20 mins",
        "cook_time": "25 mins",
        "total_time": "45 mins",
        "servings": "3 servings",
        "cuisine_path": "Myanmar",
        "url": "",
        "img_src": ""
    }
]

start_id = df["recipe_id"].max() + 1

rows = []

for i, recipe in enumerate(new_recipes):
    recipe_id = start_id + i

    row = {
        "recipe_id": recipe_id,
        "recipe_name": recipe["recipe_name"],
        "cleaned_recipe_name": clean_text(recipe["recipe_name"]),
        "ingredients": recipe["ingredients"],
        "cleaned_ingredients": clean_text(recipe["ingredients"]),
        "directions": recipe["directions"],
        "cleaned_directions": clean_text(recipe["directions"]),
        "rating": recipe["rating"],
        "prep_time": recipe["prep_time"],
        "cook_time": recipe["cook_time"],
        "total_time": recipe["total_time"],
        "servings": recipe["servings"],
        "cuisine_path": recipe["cuisine_path"],
        "url": recipe["url"],
        "img_src": recipe["img_src"]
    }

    rows.append(row)

df = pd.concat([df, pd.DataFrame(rows)], ignore_index=True)

df.to_csv(file_path, index=False)

print("Burmese recipes added successfully.")
print("New dataset shape:", df.shape)



df.loc[df["recipe_name"] == "Myanmar Tea Leaf Salad", "url"] = "https://your-recipe-url.com"
df.loc[df["recipe_name"] == "Myanmar Tea Leaf Salad", "img_src"] = "https://your-image-url.com"

df.loc[df["recipe_name"] == "Mohinga", "url"] = "https://your-recipe-url.com"
df.loc[df["recipe_name"] == "Mohinga", "img_src"] = "https://your-image-url.com"

df.loc[df["recipe_name"] == "Shan Noodles", "url"] = "https://your-recipe-url.com"
df.loc[df["recipe_name"] == "Shan Noodles", "img_src"] = "https://your-image-url.com"

df.to_csv("data/cleaned_recipes.csv", index=False)

print("Recipe URLs and images updated successfully!")