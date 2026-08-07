import os
import re
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors

from app.services.substitution import get_substitutes


class RecipeRecommender:

    def __init__(
        self,
        dataset_path="data/recipe.csv"
    ):
        # -------------------------------------------------
        # LOAD NEW DATASET
        # -------------------------------------------------

        self.recipes = pd.read_csv(dataset_path)

        # -------------------------------------------------
        # RENAME NEW DATASET COLUMNS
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
        # CHECK REQUIRED COLUMNS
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

        optional_columns = [
            "recipe_name_my",
            "ingredients_my",
            "directions_my"
        ]

        for column in optional_columns:

            if column not in self.recipes.columns:
                self.recipes[column] = ""

            self.recipes[column] = (
                self.recipes[column]
                .fillna("")
                .astype(str)
            )

        # -------------------------------------------------
        # LOCAL IMAGE FOLDER
        # -------------------------------------------------

        self.image_folder = os.path.join(
            "app",
            "static",
            "food_images"
        )

        # -------------------------------------------------
        # PREPARE INGREDIENT TEXT
        # -------------------------------------------------

        self.recipes[
            "cleaned_ingredients"
        ] = self.recipes[
            "cleaned_ingredients"
        ].apply(
            self.clean_dataset_ingredients
        )

        # -------------------------------------------------
        # TF-IDF
        # -------------------------------------------------

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        self.ingredient_matrix = (
            self.vectorizer.fit_transform(
                self.recipes[
                    "cleaned_ingredients"
                ]
            )
        )

        # -------------------------------------------------
        # NEAREST NEIGHBOURS
        # -------------------------------------------------

        self.model = NearestNeighbors(
            n_neighbors=min(
                150,
                len(self.recipes)
            ),
            metric="cosine",
            algorithm="brute"
        )

        self.model.fit(
            self.ingredient_matrix
        )

        print(
            "Recipe dataset loaded:",
            len(self.recipes)
        )

    # =====================================================
    # DATASET INGREDIENT CLEANING
    # =====================================================

    def clean_dataset_ingredients(
        self,
        text
    ):
        """
        Clean the new dataset's Cleaned_Ingredients field.

        It may look like:
        ['chicken', 'garlic', 'onion']

        This function converts it to:
        chicken garlic onion
        """

        text = str(text).lower()

        text = text.replace(
            "[",
            " "
        )

        text = text.replace(
            "]",
            " "
        )

        text = text.replace(
            "'",
            " "
        )

        text = text.replace(
            '"',
            " "
        )

        text = text.replace(
            ",",
            " "
        )

        text = re.sub(
            r"[^a-zA-Z\s]",
            " ",
            text
        )

        text = re.sub(
            r"\s+",
            " ",
            text
        ).strip()

        return text

    # =====================================================
    # INGREDIENT NORMALIZATION
    # =====================================================

    def normalize_ingredient(
        self,
        ingredient
    ):

        ingredient = str(
            ingredient
        ).lower().strip()

        ingredient = re.sub(
            r"[^a-zA-Z\s]",
            " ",
            ingredient
        )

        ingredient = re.sub(
            r"\s+",
            " ",
            ingredient
        ).strip()

        if ingredient.endswith("ies"):

            ingredient = (
                ingredient[:-3]
                + "y"
            )

        elif ingredient.endswith("es"):

            ingredient = (
                ingredient[:-2]
            )

        elif (
            ingredient.endswith("s")
            and len(ingredient) > 3
        ):

            ingredient = (
                ingredient[:-1]
            )

        return ingredient

    # =====================================================
    # IMAGE HANDLING
    # =====================================================

    def get_recipe_image(
        self,
        image_name
    ):
        """
        Use Image_Name from the new dataset to find
        the correct image inside app/static/food_images.
        """

        if pd.isna(image_name):
            return ""

        image_name = str(
            image_name
        ).strip()

        if not image_name:
            return ""

        allowed_extensions = [
            ".jpg",
            ".jpeg",
            ".png",
            ".webp"
        ]

        # -------------------------------------------------
        # Image_Name already includes extension
        # -------------------------------------------------

        existing_extension = (
            os.path.splitext(
                image_name
            )[1]
            .lower()
        )

        if existing_extension in allowed_extensions:

            full_path = os.path.join(
                self.image_folder,
                image_name
            )

            if os.path.exists(
                full_path
            ):
                return (
                    "food_images/"
                    + image_name
                )

        # -------------------------------------------------
        # Try common extensions
        # -------------------------------------------------

        for extension in allowed_extensions:

            filename = (
                image_name
                + extension
            )

            full_path = os.path.join(
                self.image_folder,
                filename
            )

            if os.path.exists(
                full_path
            ):

                return (
                    "food_images/"
                    + filename
                )

        return ""

    # =====================================================
    # INGREDIENT MATCH SCORE
    # =====================================================

    def calculate_ingredient_match(
        self,
        user_ingredients,
        recipe_ingredients
    ):

        recipe_ingredients = str(
            recipe_ingredients
        ).lower()

        valid_user_ingredients = []

        for ingredient in user_ingredients:

            cleaned = (
                self.normalize_ingredient(
                    ingredient
                )
            )

            if cleaned:

                valid_user_ingredients.append(
                    cleaned
                )

        if not valid_user_ingredients:
            return 0

        matched_count = 0

        for ingredient in valid_user_ingredients:

            if ingredient in recipe_ingredients:
                matched_count += 1

        score = (
            matched_count
            /
            len(
                valid_user_ingredients
            )
        ) * 100

        return round(
            score,
            2
        )

    # =====================================================
    # FINAL SCORE
    # =====================================================

    def calculate_final_score(
        self,
        ingredient_match_score,
        tfidf_score
    ):

        if ingredient_match_score == 100:
            return 100

        final_score = (
            ingredient_match_score
            * 0.75
        ) + (
            tfidf_score
            * 0.25
        )

        return round(
            final_score,
            2
        )

    # =====================================================
    # MISSING INGREDIENTS
    # =====================================================

    def find_missing_ingredients(
        self,
        user_ingredients,
        recipe_ingredients
    ):

        recipe_ingredients = str(
            recipe_ingredients
        ).lower()

        recipe_list = [
            item.strip()
            for item in recipe_ingredients.split(",")
            if item.strip()
        ]

        if len(recipe_list) <= 1:

            recipe_list = [
                item.strip()
                for item in recipe_ingredients.split()
                if item.strip()
            ]

        normalized_user = [
            self.normalize_ingredient(
                ingredient
            )
            for ingredient in user_ingredients
            if str(
                ingredient
            ).strip()
        ]

        missing = []

        for recipe_ingredient in recipe_list:

            found = False

            normalized_recipe = (
                self.normalize_ingredient(
                    recipe_ingredient
                )
            )

            for user_ingredient in normalized_user:

                if (
                    user_ingredient
                    and
                    (
                        user_ingredient
                        in normalized_recipe
                        or
                        normalized_recipe
                        in user_ingredient
                    )
                ):

                    found = True
                    break

            if not found:

                missing.append(
                    recipe_ingredient
                )

        return missing[:5]

    # =====================================================
    # YOUTUBE
    # =====================================================

    def create_youtube_link(
        self,
        recipe_name
    ):

        query = (
            str(recipe_name)
            .strip()
            .replace(
                " ",
                "+"
            )
        )

        return (
            "https://www.youtube.com/"
            "results?search_query="
            + query
            + "+recipe"
        )

    # =====================================================
    # BUILD RECIPE DICTIONARY
    # =====================================================

    def build_recipe_dictionary(
        self,
        recipe,
        similarity_score,
        ingredient_match_score=None,
        tfidf_score=None,
        missing_ingredients=None,
        substitutes=None
    ):

        recipe_name = str(
            recipe.get(
                "recipe_name",
                ""
            )
        )

        recipe_data = {

            # -----------------------------------------
            # ID
            # -----------------------------------------

            "recipe_id":
                int(recipe.name),

            # -----------------------------------------
            # ENGLISH
            # -----------------------------------------

            "recipe_name":
                recipe_name,

            "ingredients":
                recipe.get(
                    "ingredients",
                    ""
                ),

            "directions":
                recipe.get(
                    "directions",
                    ""
                ),

            # -----------------------------------------
            # BURMESE
            # -----------------------------------------

            "recipe_name_my":
                recipe.get(
                    "recipe_name_my",
                    ""
                ),

            "ingredients_my":
                recipe.get(
                    "ingredients_my",
                    ""
                ),

            "directions_my":
                recipe.get(
                    "directions_my",
                    ""
                ),

            # -----------------------------------------
            # IMAGE
            # -----------------------------------------

            "img_src":
                self.get_recipe_image(
                    recipe.get(
                        "image_name",
                        ""
                    )
                ),

            # -----------------------------------------
            # RECOMMENDATION SCORE
            # -----------------------------------------

            "similarity_score":
                similarity_score,

            # -----------------------------------------
            # YOUTUBE
            # -----------------------------------------

            "youtube_search":
                self.create_youtube_link(
                    recipe_name
                )
        }

        if ingredient_match_score is not None:

            recipe_data[
                "ingredient_match_score"
            ] = ingredient_match_score

        if tfidf_score is not None:

            recipe_data[
                "tfidf_score"
            ] = tfidf_score

        if missing_ingredients is not None:

            recipe_data[
                "missing_ingredients"
            ] = missing_ingredients

        if substitutes is not None:

            recipe_data[
                "substitutes"
            ] = substitutes

        return recipe_data

    # =====================================================
    # NORMAL RECOMMENDATION
    # =====================================================

    def recommend(
        self,
        user_ingredients,
        quantity_text="",
        max_time=None,
        difficulty=None,
        top_n=5
    ):
        """
        max_time and difficulty are kept in the function
        temporarily so routes.py does not break.

        The new dataset does not contain cooking-time or
        difficulty information, so these filters are currently
        ignored.
        """

        normalized_ingredients = []

        for ingredient in user_ingredients:

            if not str(
                ingredient
            ).strip():
                continue

            cleaned = (
                self.normalize_ingredient(
                    ingredient
                )
            )

            if cleaned:

                normalized_ingredients.append(
                    cleaned
                )

        if not normalized_ingredients:
            return []

        # -------------------------------------------------
        # USER QUERY
        # -------------------------------------------------

        user_input = " ".join(
            normalized_ingredients
        )

        # Quantity is not useful for TF-IDF matching
        # in this dataset, so it is intentionally not added.

        user_vector = (
            self.vectorizer.transform(
                [user_input]
            )
        )

        search_count = min(
            150,
            len(
                self.recipes
            )
        )

        distances, indices = (
            self.model.kneighbors(
                user_vector,
                n_neighbors=search_count
            )
        )

        recommendations = []

        # -------------------------------------------------
        # BUILD RECOMMENDATIONS
        # -------------------------------------------------

        for index, distance in zip(
            indices[0],
            distances[0]
        ):

            recipe = (
                self.recipes.iloc[
                    index
                ]
            )

            # ---------------------------------------------
            # TF-IDF / COSINE SCORE
            # ---------------------------------------------

            tfidf_score = round(
                max(
                    0,
                    (
                        1
                        - float(
                            distance
                        )
                    )
                    * 100
                ),
                2
            )

            # ---------------------------------------------
            # INGREDIENT MATCH
            # ---------------------------------------------

            ingredient_match_score = (
                self.calculate_ingredient_match(
                    normalized_ingredients,
                    recipe[
                        "cleaned_ingredients"
                    ]
                )
            )

            # ---------------------------------------------
            # FINAL SCORE
            # ---------------------------------------------

            final_score = (
                self.calculate_final_score(
                    ingredient_match_score,
                    tfidf_score
                )
            )

            # ---------------------------------------------
            # MISSING INGREDIENTS
            # ---------------------------------------------

            missing_ingredients = (
                self.find_missing_ingredients(
                    normalized_ingredients,
                    recipe[
                        "cleaned_ingredients"
                    ]
                )
            )

            # ---------------------------------------------
            # SUBSTITUTION
            # ---------------------------------------------

            substitute_suggestions = (
                get_substitutes(
                    missing_ingredients
                )
            )

            # ---------------------------------------------
            # BUILD RESULT
            # ---------------------------------------------

            recipe_data = (
                self.build_recipe_dictionary(
                    recipe=recipe,
                    similarity_score=final_score,
                    ingredient_match_score=ingredient_match_score,
                    tfidf_score=tfidf_score,
                    missing_ingredients=missing_ingredients,
                    substitutes=substitute_suggestions
                )
            )

            recommendations.append(
                recipe_data
            )

        # -------------------------------------------------
        # BEST SCORE FIRST
        # -------------------------------------------------

        recommendations = sorted(
            recommendations,
            key=lambda item:
                item[
                    "similarity_score"
                ],
            reverse=True
        )

        return recommendations[:top_n]

    # =====================================================
    # PERSONALIZED RECOMMENDATIONS FROM FAVOURITES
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

                history_text_parts.append(
                    item.recipe_name
                )

                saved_recipe_names.add(
                    str(
                        item.recipe_name
                    )
                    .lower()
                    .strip()
                )

            if item.searched_ingredients:

                history_text_parts.append(
                    item.searched_ingredients
                )

        history_query = (
            " ".join(
                history_text_parts
            )
            .lower()
            .strip()
        )

        if not history_query:
            return []

        user_vector = (
            self.vectorizer.transform(
                [history_query]
            )
        )

        search_count = min(
            100,
            len(
                self.recipes
            )
        )

        distances, indices = (
            self.model.kneighbors(
                user_vector,
                n_neighbors=search_count
            )
        )

        recommendations = []

        for index, distance in zip(
            indices[0],
            distances[0]
        ):

            recipe = (
                self.recipes.iloc[
                    index
                ]
            )

            recipe_name = (
                str(
                    recipe[
                        "recipe_name"
                    ]
                )
                .lower()
                .strip()
            )

            # Skip recipes already saved
            if recipe_name in saved_recipe_names:
                continue

            tfidf_score = round(
                max(
                    0,
                    (
                        1
                        - float(
                            distance
                        )
                    )
                    * 100
                ),
                2
            )

            recipe_data = (
                self.build_recipe_dictionary(
                    recipe=recipe,
                    similarity_score=tfidf_score
                )
            )

            recommendations.append(
                recipe_data
            )

            if (
                len(
                    recommendations
                )
                >= top_n
            ):
                break

        return recommendations
    
    