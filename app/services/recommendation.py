import ast
import os
import re

import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors

from app.services.substitution import get_substitutes


class RecipeRecommender:


    SUPPORTING_INGREDIENTS = {
        "salt",
        "pepper",
        "black pepper",
        "white pepper",
        "water",
        "oil",
        "cooking oil",
        "vegetable oil",
        "olive oil",
        "sesame oil",
        "butter",
        "sugar",
        "brown sugar",
        "honey",
        "garlic",
        "ginger",
        "turmeric",
        "cumin",
        "coriander",
        "cinnamon",
        "cardamom",
        "clove",
        "chili",
        "chilli",
        "chili powder",
        "paprika",
        "fish sauce",
        "soy sauce",
        "oyster sauce",
        "lime",
        "lime juice",
        "lemon",
        "lemon juice",
        "vinegar",
        "spring onion",
        "green onion",
        "parsley",
        "cilantro",
        "stock",
        "broth"
    }

    # =====================================================
    # MEASUREMENT / PREPARATION WORDS
    # =====================================================

    INGREDIENT_NOISE_WORDS = {
        "cup",
        "cups",
        "tablespoon",
        "tablespoons",
        "teaspoon",
        "teaspoons",
        "tbsp",
        "tsp",
        "pound",
        "pounds",
        "ounce",
        "ounces",
        "oz",
        "gram",
        "grams",
        "kg",
        "g",
        "ml",
        "liter",
        "liters",
        "large",
        "small",
        "medium",
        "fresh",
        "ground",
        "chopped",
        "finely",
        "sliced",
        "diced",
        "minced",
        "crushed",
        "peeled",
        "grated",
        "shredded",
        "optional",
        "divided",
        "taste",
        "to",
        "and",
        "or",
        "of",
        "for",
        "with"
    }

    # =====================================================
    # SYNONYM / NORMAL FORM MAPPING
    # =====================================================

    INGREDIENT_SYNONYMS = {
        "tomatoes": "tomato",
        "potatoes": "potato",
        "onions": "onion",
        "eggs": "egg",
        "chilies": "chili",
        "chillies": "chili",
        "chilli": "chili",
        "chilli powder": "chili powder",
        "garlic cloves": "garlic",
        "cloves garlic": "garlic",
        "spring onions": "spring onion",
        "green onions": "green onion",
        "scallions": "spring onion",
        "scallion": "spring onion",
        "coriander leaves": "coriander",
        "cilantro leaves": "cilantro",
        "bell peppers": "bell pepper",
        "capsicum": "bell pepper",
        "aubergine": "eggplant",
        "brinjal": "eggplant",
        "courgette": "zucchini",
        "prawns": "shrimp",
        "prawn": "shrimp",
        "shrimps": "shrimp",
        "beef mince": "ground beef",
        "minced beef": "ground beef",
        "chicken breasts": "chicken breast",
        "chicken thighs": "chicken thigh"
    }

    # =====================================================
    # INITIALIZATION
    # =====================================================

    def __init__(self, dataset_path="data/recipe.csv"):

        # -------------------------------------------------
        # LOAD DATASET
        # -------------------------------------------------

        self.recipes = pd.read_csv(dataset_path)

        # -------------------------------------------------
        # RENAME DATASET COLUMNS
        # -------------------------------------------------

        self.recipes = self.recipes.rename(
            columns={
                "Title": "recipe_name",
                "Ingredients": "ingredients",
                "Instructions": "directions",
                "Image_Name": "image_name",
                "Cleaned_Ingredients": "cleaned_ingredients"
            }
        )

        # -------------------------------------------------
        # REQUIRED COLUMNS
        # -------------------------------------------------

        required_columns = [
            "recipe_name",
            "ingredients",
            "directions",
            "image_name",
            "cleaned_ingredients"
        ]

        for column in required_columns:
            if column not in self.recipes.columns:
                self.recipes[column] = ""

            self.recipes[column] = (
                self.recipes[column]
                .fillna("")
                .astype(str)
            )

        # -------------------------------------------------
        # OPTIONAL BURMESE COLUMNS
        # -------------------------------------------------

        burmese_columns = [
            "recipe_name_my",
            "ingredients_my",
            "directions_my"
        ]

        for column in burmese_columns:
            if column not in self.recipes.columns:
                self.recipes[column] = ""

            self.recipes[column] = (
                self.recipes[column]
                .fillna("")
                .astype(str)
            )

        # -------------------------------------------------
        # IMAGE DIRECTORY
        # -------------------------------------------------

        self.image_folder = os.path.join(
            "app",
            "static",
            "food_images"
        )

        # -------------------------------------------------
        # CLEAN AND NORMALISE INGREDIENT TEXT
        # -------------------------------------------------

        self.recipes["cleaned_ingredients"] = (
            self.recipes["cleaned_ingredients"]
            .apply(self.clean_dataset_ingredients)
        )

        self.recipes["normalized_ingredients"] = (
            self.recipes["cleaned_ingredients"]
            .apply(self.normalize_ingredient_text)
        )

        # -------------------------------------------------
        # TF-IDF
        # -------------------------------------------------

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        self.ingredient_matrix = self.vectorizer.fit_transform(
            self.recipes["normalized_ingredients"]
        )

        # -------------------------------------------------
        # KNN
        # -------------------------------------------------

        self.model = NearestNeighbors(
            n_neighbors=min(150, len(self.recipes)),
            metric="cosine",
            algorithm="brute"
        )

        self.model.fit(self.ingredient_matrix)

        print("Recipe dataset loaded:", len(self.recipes))

    # =====================================================
    # DATASET CLEANING
    # =====================================================

    def clean_dataset_ingredients(self, text):
        """
        Cleans raw dataset ingredient text.
        This keeps only useful alphabetic ingredient words.
        """

        text = str(text).lower()

        text = text.replace("[", " ")
        text = text.replace("]", " ")
        text = text.replace("'", " ")
        text = text.replace('"', " ")
        text = text.replace(",", " ")

        text = re.sub(r"[^a-zA-Z\s]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()

        return text

    # =====================================================
    # NORMALISE FULL INGREDIENT TEXT
    # =====================================================

    def normalize_ingredient_text(self, text):
        """
        Normalises full ingredient text for TF-IDF.

        This helps the system treat similar forms as the same:
        tomatoes -> tomato
        onions -> onion
        chillies -> chili
        garlic cloves -> garlic
        """

        if not isinstance(text, str):
            return ""

        text = text.lower()

        # Remove numbers and fractions
        text = re.sub(r"\d+([./]\d+)?", " ", text)

        # Remove punctuation
        text = re.sub(r"[^a-zA-Z\s]", " ", text)

        # Fix spacing
        text = re.sub(r"\s+", " ", text).strip()

        # Apply phrase synonyms first
        for old, new in self.INGREDIENT_SYNONYMS.items():
            old_pattern = r"\b" + re.escape(old) + r"\b"
            text = re.sub(old_pattern, new, text)

        words = []

        for word in text.split():
            if word in self.INGREDIENT_NOISE_WORDS:
                continue

            word = self.singularize_word(word)

            if word:
                words.append(word)

        return " ".join(words)

    # =====================================================
    # SIMPLE SINGULARISATION
    # =====================================================

    def singularize_word(self, word):
        """
        Converts common plural ingredient words to singular form.
        This is simple and safe for common recipe ingredients.
        """

        word = str(word).lower().strip()

        if not word:
            return ""

        # Do not change very short words
        if len(word) <= 3:
            return word

        # berries -> berry
        if word.endswith("ies"):
            return word[:-3] + "y"

        # tomatoes -> tomato, potatoes -> potato
        if word.endswith("oes"):
            return word[:-2]

        # dishes like "classes" should not become wrong
        if word.endswith("sses"):
            return word

        # boxes -> box, sauces -> sauce
        if word.endswith("es") and len(word) > 4:
            return word[:-2]

        # onions -> onion, eggs -> egg
        if word.endswith("s") and not word.endswith("ss"):
            return word[:-1]

        return word

    # =====================================================
    # NORMALIZE ONE INGREDIENT
    # =====================================================

    def normalize_ingredient(self, ingredient):
        """
        Normalises a single ingredient phrase.
        Used for user input, main ingredient matching,
        missing ingredient detection, and supporting ingredient checks.
        """

        ingredient = str(ingredient).lower().strip()

        if not ingredient:
            return ""

        ingredient = self.normalize_ingredient_text(ingredient)

        return ingredient

    # =====================================================
    # PARSE ORIGINAL INGREDIENT LIST
    # =====================================================

    def parse_recipe_ingredients(self, ingredient_text):
        """
        Preserves complete ingredient phrases.

        Supports dataset values such as:
        ['2 chicken breasts', '1 onion', '2 tomatoes']

        Also supports normal comma-separated text.
        """

        if pd.isna(ingredient_text):
            return []

        text = str(ingredient_text).strip()

        if not text:
            return []

        ingredients = []

        # -------------------------------------------------
        # TRY PYTHON-LIST FORMAT
        # -------------------------------------------------

        try:
            parsed = ast.literal_eval(text)

            if isinstance(parsed, list):
                ingredients = [
                    str(item)
                    for item in parsed
                ]

        except (ValueError, SyntaxError):
            pass

        # -------------------------------------------------
        # FALLBACK TO COMMA SEPARATION
        # -------------------------------------------------

        if not ingredients:
            ingredients = [
                item.strip()
                for item in text.split(",")
                if item.strip()
            ]

        return ingredients

    # =====================================================
    # SUPPORTING INGREDIENT CHECK
    # =====================================================

    def is_supporting_ingredient(self, ingredient):

        normalized = self.normalize_ingredient(ingredient)

        if not normalized:
            return True

        if normalized in self.SUPPORTING_INGREDIENTS:
            return True

        for supporting in self.SUPPORTING_INGREDIENTS:
            if (
                normalized == supporting
                or normalized.endswith(" " + supporting)
            ):
                return True

        return False

    # =====================================================
    # IDENTIFY MAIN INGREDIENTS
    # =====================================================

    def identify_main_ingredients(self, recipe_ingredients, max_main=5):
        """
        Rule-based main ingredient detector.

        Main ingredients:
        substantial recipe ingredients.

        Supporting ingredients:
        seasonings, sauces, oils, spices, etc.
        """

        ingredient_list = self.parse_recipe_ingredients(recipe_ingredients)

        main_ingredients = []

        for ingredient in ingredient_list:
            normalized = self.normalize_ingredient(ingredient)

            if not normalized:
                continue

            if self.is_supporting_ingredient(normalized):
                continue

            if normalized not in main_ingredients:
                main_ingredients.append(normalized)

        # -------------------------------------------------
        # FALLBACK
        # -------------------------------------------------

        if not main_ingredients:
            for ingredient in ingredient_list:
                normalized = self.normalize_ingredient(ingredient)

                if normalized and normalized not in main_ingredients:
                    main_ingredients.append(normalized)

                if len(main_ingredients) >= max_main:
                    break

        return main_ingredients[:max_main]

    # =====================================================
    # IMAGE HANDLING
    # =====================================================

    def get_recipe_image(self, image_name):

        if pd.isna(image_name):
            return ""

        image_name = str(image_name).strip()

        if not image_name:
            return ""

        allowed_extensions = [
            ".jpg",
            ".jpeg",
            ".png",
            ".webp"
        ]

        existing_extension = (
            os.path.splitext(image_name)[1]
            .lower()
        )

        # Image_Name already includes extension
        if existing_extension in allowed_extensions:
            full_path = os.path.join(
                self.image_folder,
                image_name
            )

            if os.path.exists(full_path):
                return "food_images/" + image_name

        # Try common extensions
        for extension in allowed_extensions:
            filename = image_name + extension

            full_path = os.path.join(
                self.image_folder,
                filename
            )

            if os.path.exists(full_path):
                return "food_images/" + filename

        return ""

    # =====================================================
    # GENERAL INGREDIENT MATCH
    # =====================================================

    def calculate_ingredient_match(
        self,
        user_ingredients,
        recipe_ingredients
    ):

        recipe_text = self.normalize_ingredient_text(recipe_ingredients)

        valid_user_ingredients = []

        for ingredient in user_ingredients:
            cleaned = self.normalize_ingredient(ingredient)

            if cleaned and cleaned not in valid_user_ingredients:
                valid_user_ingredients.append(cleaned)

        if not valid_user_ingredients:
            return 0

        matched = 0

        for ingredient in valid_user_ingredients:
            if ingredient in recipe_text:
                matched += 1

        score = (
            matched
            / len(valid_user_ingredients)
        ) * 100

        return round(score, 2)

    # =====================================================
    # MAIN INGREDIENT MATCH SCORE
    # =====================================================

    def calculate_main_ingredient_match(
        self,
        user_ingredients,
        main_ingredients
    ):
        """
        Measures whether the ingredients entered by the user
        match the important/main ingredients of the recipe.
        """

        if not main_ingredients:
            return 0

        normalized_user = []

        for ingredient in user_ingredients:
            normalized = self.normalize_ingredient(ingredient)

            if normalized and normalized not in normalized_user:
                normalized_user.append(normalized)

        if not normalized_user:
            return 0

        match_count = 0

        for user_ingredient in normalized_user:
            for main_ingredient in main_ingredients:
                if (
                    user_ingredient in main_ingredient
                    or main_ingredient in user_ingredient
                ):
                    match_count += 1
                    break

        score = (
            match_count
            / len(normalized_user)
        ) * 100

        return round(score, 2)

    # =====================================================
    # FINAL HYBRID SCORE
    # =====================================================

    def calculate_final_score(
        self,
        ingredient_match_score,
        main_ingredient_match_score,
        tfidf_score
    ):
        """
        Hybrid recommendation score.

        45% general ingredient match
        35% main ingredient match
        20% TF-IDF cosine similarity
        """

        final_score = (
            ingredient_match_score * 0.45
        ) + (
            main_ingredient_match_score * 0.35
        ) + (
            tfidf_score * 0.20
        )

        # Bonus when all user ingredients match
        if (
            ingredient_match_score == 100
            and main_ingredient_match_score == 100
        ):
            final_score += 5

        final_score = min(final_score, 100)

        return round(final_score, 2)

    # =====================================================
    # MISSING INGREDIENTS
    # =====================================================

    def find_missing_ingredients(
        self,
        user_ingredients,
        recipe_ingredients
    ):

        ingredient_list = self.parse_recipe_ingredients(recipe_ingredients)

        normalized_user = [
            self.normalize_ingredient(ingredient)
            for ingredient in user_ingredients
            if str(ingredient).strip()
        ]

        missing = []

        for recipe_ingredient in ingredient_list:
            normalized_recipe = self.normalize_ingredient(recipe_ingredient)

            if not normalized_recipe:
                continue

            found = False

            for user_ingredient in normalized_user:
                if (
                    user_ingredient
                    and (
                        user_ingredient in normalized_recipe
                        or normalized_recipe in user_ingredient
                    )
                ):
                    found = True
                    break

            if not found:
                if not self.is_supporting_ingredient(normalized_recipe):
                    if normalized_recipe not in missing:
                        missing.append(normalized_recipe)

        return missing[:5]

    # =====================================================
    # YOUTUBE
    # =====================================================

    def create_youtube_link(self, recipe_name):

        query = (
            str(recipe_name)
            .strip()
            .replace(" ", "+")
        )

        return (
            "https://www.youtube.com/"
            "results?search_query="
            + query
            + "+recipe"
        )

    # =====================================================
    # BUILD RESULT DICTIONARY
    # =====================================================

    def build_recipe_dictionary(
        self,
        recipe,
        similarity_score,
        ingredient_match_score=None,
        main_ingredient_match_score=None,
        tfidf_score=None,
        main_ingredients=None,
        missing_ingredients=None,
        substitutes=None
    ):

        recipe_name = str(
            recipe.get("recipe_name", "")
        )

        recipe_data = {
            "recipe_id": int(recipe.name),

            "recipe_name": recipe_name,

            "ingredients": recipe.get(
                "ingredients",
                ""
            ),

            "directions": recipe.get(
                "directions",
                ""
            ),

            # Burmese
            "recipe_name_my": recipe.get(
                "recipe_name_my",
                ""
            ),

            "ingredients_my": recipe.get(
                "ingredients_my",
                ""
            ),

            "directions_my": recipe.get(
                "directions_my",
                ""
            ),

            # Image
            "img_src": self.get_recipe_image(
                recipe.get("image_name", "")
            ),

            # Recommendation
            "similarity_score": similarity_score,

            # Main ingredients
            "main_ingredients": main_ingredients or [],

            # YouTube
            "youtube_search": self.create_youtube_link(recipe_name)
        }

        if ingredient_match_score is not None:
            recipe_data["ingredient_match_score"] = (
                ingredient_match_score
            )

        if main_ingredient_match_score is not None:
            recipe_data["main_ingredient_match_score"] = (
                main_ingredient_match_score
            )

        if tfidf_score is not None:
            recipe_data["tfidf_score"] = tfidf_score

        if missing_ingredients is not None:
            recipe_data["missing_ingredients"] = missing_ingredients

        if substitutes is not None:
            recipe_data["substitutes"] = substitutes

        return recipe_data

    # =====================================================
    # RECOMMEND
    # =====================================================

    def recommend(
        self,
        user_ingredients,
        quantity_text="",
        top_n=5
    ):

        normalized_ingredients = []

        for ingredient in user_ingredients:
            if not str(ingredient).strip():
                continue

            cleaned = self.normalize_ingredient(ingredient)

            if cleaned and cleaned not in normalized_ingredients:
                normalized_ingredients.append(cleaned)

        if not normalized_ingredients:
            return []

        # -------------------------------------------------
        # USER QUERY
        # -------------------------------------------------

        user_input = " ".join(normalized_ingredients)
        user_input = self.normalize_ingredient_text(user_input)

        user_vector = self.vectorizer.transform([user_input])

        # Search more candidates so reranking has enough recipes
        search_count = min(250, len(self.recipes))

        distances, indices = self.model.kneighbors(
            user_vector,
            n_neighbors=search_count
        )

        recommendations = []

        # -------------------------------------------------
        # PROCESS CANDIDATES
        # -------------------------------------------------

        for index, distance in zip(indices[0], distances[0]):

            recipe = self.recipes.iloc[index]

            # ---------------------------------------------
            # TF-IDF SCORE
            # ---------------------------------------------

            tfidf_score = round(
                max(
                    0,
                    (1 - float(distance)) * 100
                ),
                2
            )

            # ---------------------------------------------
            # GENERAL INGREDIENT MATCH
            # ---------------------------------------------

            ingredient_match_score = self.calculate_ingredient_match(
                normalized_ingredients,
                recipe["normalized_ingredients"]
            )

            # ---------------------------------------------
            # MAIN INGREDIENT DETECTION
            # ---------------------------------------------

            main_ingredients = self.identify_main_ingredients(
                recipe["ingredients"]
            )

            # ---------------------------------------------
            # MAIN INGREDIENT MATCH
            # ---------------------------------------------

            main_ingredient_match_score = (
                self.calculate_main_ingredient_match(
                    normalized_ingredients,
                    main_ingredients
                )
            )

            # ---------------------------------------------
            # FINAL HYBRID SCORE
            # ---------------------------------------------

            final_score = self.calculate_final_score(
                ingredient_match_score,
                main_ingredient_match_score,
                tfidf_score
            )

            # ---------------------------------------------
            # MISSING INGREDIENTS
            # ---------------------------------------------

            missing_ingredients = self.find_missing_ingredients(
                normalized_ingredients,
                recipe["ingredients"]
            )

            # ---------------------------------------------
            # SUBSTITUTION
            # ---------------------------------------------

            substitute_suggestions = get_substitutes(
                missing_ingredients
            )

            # ---------------------------------------------
            # BUILD RESULT
            # ---------------------------------------------

            recipe_data = self.build_recipe_dictionary(
                recipe=recipe,
                similarity_score=final_score,
                ingredient_match_score=ingredient_match_score,
                main_ingredient_match_score=main_ingredient_match_score,
                tfidf_score=tfidf_score,
                main_ingredients=main_ingredients,
                missing_ingredients=missing_ingredients,
                substitutes=substitute_suggestions
            )

            recommendations.append(recipe_data)

        # -------------------------------------------------
        # SORT BEST RESULTS
        # -------------------------------------------------

        recommendations = sorted(
            recommendations,
            key=lambda item: (
                item["similarity_score"],
                item.get("main_ingredient_match_score", 0),
                item.get("ingredient_match_score", 0)
            ),
            reverse=True
        )

        return recommendations[:top_n]

    # =====================================================
    # PERSONALIZED RECOMMENDATION
    # =====================================================

    def recommend_from_history(
        self,
        history_items,
        top_n=4
    ):

        if not history_items:
            return []

        history_text_parts = []
        saved_recipe_names = set()

        for item in history_items:

            if item.recipe_name:
                history_text_parts.append(item.recipe_name)

                saved_recipe_names.add(
                    str(item.recipe_name)
                    .lower()
                    .strip()
                )

            if item.searched_ingredients:
                history_text_parts.append(item.searched_ingredients)

        history_query = (
            " ".join(history_text_parts)
            .lower()
            .strip()
        )

        history_query = self.normalize_ingredient_text(history_query)

        if not history_query:
            return []

        user_vector = self.vectorizer.transform([history_query])

        search_count = min(150, len(self.recipes))

        distances, indices = self.model.kneighbors(
            user_vector,
            n_neighbors=search_count
        )

        recommendations = []

        for index, distance in zip(indices[0], distances[0]):

            recipe = self.recipes.iloc[index]

            recipe_name = (
                str(recipe["recipe_name"])
                .lower()
                .strip()
            )

            if recipe_name in saved_recipe_names:
                continue

            tfidf_score = round(
                max(
                    0,
                    (1 - float(distance)) * 100
                ),
                2
            )

            main_ingredients = self.identify_main_ingredients(
                recipe["ingredients"]
            )

            recipe_data = self.build_recipe_dictionary(
                recipe=recipe,
                similarity_score=tfidf_score,
                tfidf_score=tfidf_score,
                main_ingredients=main_ingredients
            )

            recommendations.append(recipe_data)

            if len(recommendations) >= top_n:
                break

        return recommendations
    