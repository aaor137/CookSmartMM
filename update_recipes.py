import pandas as pd

df = pd.read_csv("data/cleaned_recipes.csv")


df.loc[df["recipe_name"] == "Myanmar Tea Leaf Salad", "img_src"] = "/Users/aaor/Desktop/Final Year/CookSmartMM-main/app/static/images/tea_leave.jpeg"