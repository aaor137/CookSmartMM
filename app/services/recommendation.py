import pandas as pd
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors
from app.services.substitution import get_substitutes


class RecipeRecommender:
    def __init__(self, dataset_path="data/cleaned_recipes.csv"):
        self.recipes = pd.read_csv(dataset_path)

        self.recipes["cleaned_ingredients"] = self.recipes["cleaned_ingredients"].fillna("")
        self.recipes["total_time"] = self.recipes["total_time"].fillna("")
        self.recipes["rating"] = self.recipes["rating"].fillna("Not available")
        self.recipes["img_src"] = self.recipes["img_src"].fillna("")
        self.recipes["url"] = self.recipes["url"].fillna("")
        self.recipes["cuisine_path"] = self.recipes["cuisine_path"].fillna("")
        self.recipes["servings"] = self.recipes["servings"].fillna("Not available")
        self.recipes["prep_time"] = self.recipes["prep_time"].fillna("Not available")
        self.recipes["cook_time"] = self.recipes["cook_time"].fillna("Not available")

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        self.ingredient_matrix = self.vectorizer.fit_transform(
            self.recipes["cleaned_ingredients"]
        )

        self.model = NearestNeighbors(
            n_neighbors=min(150, len(self.recipes)),
            metric="cosine",
            algorithm="brute"
        )

        self.model.fit(self.ingredient_matrix)

    def normalize_ingredient(self, ingredient):
        ingredient = str(ingredient).lower().strip()
        ingredient = re.sub(r"[^a-zA-Z\s]", " ", ingredient)
        ingredient = re.sub(r"\s+", " ", ingredient).strip()

        if ingredient.endswith("ies"):
            ingredient = ingredient[:-3] + "y"
        elif ingredient.endswith("es"):
            ingredient = ingredient[:-2]
        elif ingredient.endswith("s") and len(ingredient) > 3:
            ingredient = ingredient[:-1]

        return ingredient

    def extract_minutes(self, time_text):
        if pd.isna(time_text):
            return None

        time_text = str(time_text).lower()

        hours = 0
        minutes = 0

        hour_match = re.search(r"(\d+)\s*(hr|hrs|hour|hours)", time_text)
        minute_match = re.search(r"(\d+)\s*(min|mins|minute|minutes)", time_text)

        if hour_match:
            hours = int(hour_match.group(1))

        if minute_match:
            minutes = int(minute_match.group(1))

        if not hour_match and not minute_match:
            number_match = re.search(r"\d+", time_text)
            if number_match:
                minutes = int(number_match.group())

        return hours * 60 + minutes

    def estimate_difficulty(self, total_time):
        minutes = self.extract_minutes(total_time)

        if minutes is None:
            return "Medium"

        if minutes <= 30:
            return "Easy"
        elif minutes <= 60:
            return "Medium"
        else:
            return "Hard"

    def calculate_ingredient_match(self, user_ingredients, recipe_ingredients):
        recipe_ingredients = str(recipe_ingredients).lower()

        valid_user_ingredients = []

        for ingredient in user_ingredients:
            cleaned_ingredient = self.normalize_ingredient(ingredient)

            if cleaned_ingredient:
                valid_user_ingredients.append(cleaned_ingredient)

        if len(valid_user_ingredients) == 0:
            return 0

        matched_count = 0

        for ingredient in valid_user_ingredients:
            if ingredient in recipe_ingredients:
                matched_count += 1

        return round((matched_count / len(valid_user_ingredients)) * 100, 2)

    def calculate_final_score(self, ingredient_match_score, tfidf_score):
        if ingredient_match_score == 100:
            return 100

        final_score = (ingredient_match_score * 0.75) + (tfidf_score * 0.25)

        return round(final_score, 2)

    def find_missing_ingredients(self, user_ingredients, recipe_ingredients):
        recipe_ingredients = str(recipe_ingredients).lower()

        recipe_list = [
            ingredient.strip()
            for ingredient in recipe_ingredients.split(",")
            if ingredient.strip()
        ]

        missing = []

        for ingredient in recipe_list:
            found = False

            for user_ingredient in user_ingredients:
                if self.normalize_ingredient(user_ingredient) in ingredient:
                    found = True
                    break

            if not found:
                missing.append(ingredient)

        return missing[:5]

    def create_youtube_link(self, recipe_name):
        return (
            "https://www.youtube.com/results?search_query="
            + str(recipe_name).replace(" ", "+")
            + "+recipe"
        )

    def build_recipe_dictionary(
        self,
        recipe,
        estimated_difficulty,
        similarity_score,
        ingredient_match_score=None,
        tfidf_score=None,
        missing_ingredients=None,
        substitutes=None
    ):
        recipe_data = {
    "recipe_id": recipe["recipe_id"],

    # English
    "recipe_name": recipe["recipe_name"],
    "ingredients": recipe["ingredients"],
    "directions": recipe["directions"],

    # Burmese
    "recipe_name_my": recipe.get("recipe_name_my", ""),
    "ingredients_my": recipe.get("ingredients_my", ""),
    "directions_my": recipe.get("directions_my", ""),

    "rating": recipe["rating"],
    "prep_time": recipe["prep_time"],
    "cook_time": recipe["cook_time"],
    "total_time": recipe["total_time"],
    "servings": recipe["servings"],
    "cuisine_path": recipe["cuisine_path"],
    "url": recipe["url"],
    "img_src": recipe["img_src"],
    "difficulty": estimated_difficulty,
    "similarity_score": similarity_score,
    "youtube_search": self.create_youtube_link(recipe["recipe_name"])
}
        if ingredient_match_score is not None:
            recipe_data["ingredient_match_score"] = ingredient_match_score

        if tfidf_score is not None:
            recipe_data["tfidf_score"] = tfidf_score

        if missing_ingredients is not None:
            recipe_data["missing_ingredients"] = missing_ingredients

        if substitutes is not None:
            recipe_data["substitutes"] = substitutes

        return recipe_data

    def recommend(
        self,
        user_ingredients,
        quantity_text="",
        max_time=None,
        difficulty=None,
        top_n=5
    ):
        user_ingredients = [
            self.normalize_ingredient(ingredient)
            for ingredient in user_ingredients
            if ingredient.strip()
        ]

        user_input = " ".join(user_ingredients)

        if quantity_text:
            user_input = user_input + " " + quantity_text

        user_input = user_input.lower()

        user_vector = self.vectorizer.transform([user_input])

        search_count = min(150, len(self.recipes))

        distances, indices = self.model.kneighbors(
            user_vector,
            n_neighbors=search_count
        )

        recommendations = []

        for index, distance in zip(indices[0], distances[0]):
            recipe = self.recipes.iloc[index]

            recipe_time = self.extract_minutes(recipe["total_time"])

            if max_time:
                if recipe_time is not None and recipe_time > int(max_time):
                    continue

            estimated_difficulty = self.estimate_difficulty(recipe["total_time"])

            if difficulty:
                if estimated_difficulty.lower() != difficulty.lower():
                    continue

            tfidf_score = round((1 - distance) * 100, 2)

            ingredient_match_score = self.calculate_ingredient_match(
                user_ingredients,
                recipe["cleaned_ingredients"]
            )

            final_score = self.calculate_final_score(
                ingredient_match_score,
                tfidf_score
            )

            missing_ingredients = self.find_missing_ingredients(
                user_ingredients,
                recipe["cleaned_ingredients"]
            )

            substitute_suggestions = get_substitutes(missing_ingredients)

            recipe_data = self.build_recipe_dictionary(
                recipe=recipe,
                estimated_difficulty=estimated_difficulty,
                similarity_score=final_score,
                ingredient_match_score=ingredient_match_score,
                tfidf_score=tfidf_score,
                missing_ingredients=missing_ingredients,
                substitutes=substitute_suggestions
            )

            recommendations.append(recipe_data)

        recommendations = sorted(
            recommendations,
            key=lambda x: x["similarity_score"],
            reverse=True
        )

        return recommendations[:top_n]

    def recommend_from_history(self, history_items, top_n=4):
        if not history_items:
            return []

        history_text_parts = []
        saved_recipe_names = []

        for item in history_items:
            if item.recipe_name:
                history_text_parts.append(item.recipe_name)
                saved_recipe_names.append(item.recipe_name.lower())

            if item.searched_ingredients:
                history_text_parts.append(item.searched_ingredients)

        history_query = " ".join(history_text_parts).lower()

        if not history_query.strip():
            return []

        user_vector = self.vectorizer.transform([history_query])

        search_count = min(100, len(self.recipes))

        distances, indices = self.model.kneighbors(
            user_vector,
            n_neighbors=search_count
        )

        recommendations = []

        for index, distance in zip(indices[0], distances[0]):
            recipe = self.recipes.iloc[index]

            recipe_name = str(recipe["recipe_name"]).lower()

            if recipe_name in saved_recipe_names:
                continue

            estimated_difficulty = self.estimate_difficulty(recipe["total_time"])
            tfidf_score = round((1 - distance) * 100, 2)

            recipe_data = self.build_recipe_dictionary(
                recipe=recipe,
                estimated_difficulty=estimated_difficulty,
                similarity_score=tfidf_score
            )

            recommendations.append(recipe_data)

            if len(recommendations) == top_n:
                break

        return recommendations

    
    