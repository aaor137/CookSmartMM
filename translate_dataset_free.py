import pandas as pd
import time
from deep_translator import GoogleTranslator

INPUT_FILE = "data/cleaned_recipes.csv"
OUTPUT_FILE = "data/cleaned_recipes.csv"

df = pd.read_csv(INPUT_FILE)

translator = GoogleTranslator(source="en", target="my")

for col in ["recipe_name_my", "ingredients_my", "directions_my"]:
    if col not in df.columns:
        df[col] = ""

def translate_text(text):
    if pd.isna(text) or str(text).strip() == "":
        return ""

    try:
        return translator.translate(str(text))
    except Exception as e:
        print("Translation failed:", e)
        return ""

for index, row in df.iterrows():
    print(f"Translating {index + 1}/{len(df)}")

    if str(row["recipe_name_my"]).strip() == "":
        df.at[index, "recipe_name_my"] = translate_text(row["recipe_name"])

    if str(row["ingredients_my"]).strip() == "":
        df.at[index, "ingredients_my"] = translate_text(row["ingredients"])

    if str(row["directions_my"]).strip() == "":
        df.at[index, "directions_my"] = translate_text(row["directions"])

    if index % 10 == 0:
        df.to_csv(OUTPUT_FILE, index=False)

    time.sleep(0.5)

df.to_csv(OUTPUT_FILE, index=False)

print("Burmese translation completed.")