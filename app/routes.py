import ast
import re

import pandas as pd

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    session,
    url_for,
    flash
)

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from app import db
from app.models import User, UserHistory
from app.services.recommendation import RecipeRecommender
from app.translations import translations


# =========================================================
# BLUEPRINT
# =========================================================

main = Blueprint(
    "main",
    __name__
)


# =========================================================
# LOAD RECOMMENDER ONCE
# =========================================================

recommender = RecipeRecommender(
    dataset_path="data/recipe.csv"
)


# =========================================================
# TRANSLATION
# =========================================================

def get_text():
    language = session.get(
        "language",
        "en"
    )

    if language not in translations:
        language = "en"

    return translations[language]


# =========================================================
# INGREDIENT AUTOCOMPLETE
# =========================================================

def clean_ingredient_for_suggestion(text):
    """
    Remove quantities and unnecessary words from
    ingredients before showing autocomplete suggestions.
    """

    text = str(text).lower().strip()

    # Remove numbers
    text = re.sub(
        r"\d+([./]\d+)?",
        " ",
        text
    )

    # Remove punctuation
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

    unwanted_words = {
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
        "ml",
        "liter",
        "liters",
        "chopped",
        "sliced",
        "diced",
        "minced",
        "fresh",
        "ground",
        "large",
        "small",
        "medium",
        "finely",
        "thinly",
        "roughly",
        "divided",
        "optional",
        "taste"
    }

    words = [
        word
        for word in text.split()
        if word not in unwanted_words
        and len(word) > 1
    ]

    return " ".join(words)


def load_ingredient_list():
    """
    Read ingredients from the NEW recipe.csv dataset.

    New dataset column:
    Cleaned_Ingredients
    """

    df = pd.read_csv(
        "data/recipe.csv"
    )

    suggestions = set()

    if "Cleaned_Ingredients" not in df.columns:
        print(
            "WARNING: Cleaned_Ingredients column not found."
        )

        return []

    for value in df[
        "Cleaned_Ingredients"
    ].dropna():

        value = str(value).strip()

        # ---------------------------------------------
        # Try reading Python-style list
        #
        # Example:
        # ['egg', 'onion', 'garlic']
        # ---------------------------------------------

        try:
            parsed = ast.literal_eval(
                value
            )

            if isinstance(
                parsed,
                list
            ):

                ingredient_items = parsed

            else:
                ingredient_items = [
                    value
                ]

        except (
            ValueError,
            SyntaxError
        ):

            ingredient_items = (
                value.split(",")
            )

        # ---------------------------------------------
        # Build suggestion list
        # ---------------------------------------------

        for ingredient in ingredient_items:

            cleaned = (
                clean_ingredient_for_suggestion(
                    ingredient
                )
            )

            if cleaned:
                suggestions.add(
                    cleaned
                )

    ingredient_list = sorted(
        suggestions
    )

    print(
        "Ingredient suggestions loaded:",
        len(ingredient_list)
    )

    return ingredient_list


INGREDIENT_LIST = load_ingredient_list()


# =========================================================
# HOME PAGE
# =========================================================

@main.route("/")
def home():

    history_recommendations = []

    if current_user.is_authenticated:

        user_history = (
            UserHistory.query
            .filter_by(
                user_id=current_user.id
            )
            .order_by(
                UserHistory.saved_at.desc()
            )
            .limit(5)
            .all()
        )

        history_recommendations = (
            recommender.recommend_from_history(
                user_history,
                top_n=4
            )
        )

    return render_template(
        "index.html",
        ingredient_suggestions=INGREDIENT_LIST,
        history_recommendations=history_recommendations,
        t=get_text()
    )


# =========================================================
# RECIPE RECOMMENDATION
# =========================================================

@main.route(
    "/recommend",
    methods=["POST"]
)
def recommend():

    # -----------------------------------------------------
    # Ingredient 1
    # -----------------------------------------------------

    ingredient1 = request.form.get(
        "ingredient1",
        ""
    ).strip().lower()

    # -----------------------------------------------------
    # Ingredient 2
    # -----------------------------------------------------

    ingredient2 = request.form.get(
        "ingredient2",
        ""
    ).strip().lower()

    # -----------------------------------------------------
    # Ingredient 3
    # -----------------------------------------------------

    ingredient3 = request.form.get(
        "ingredient3",
        ""
    ).strip().lower()

    # -----------------------------------------------------
    # Quantities
    # -----------------------------------------------------

    weight1 = request.form.get(
        "weight1",
        ""
    ).strip()

    weight2 = request.form.get(
        "weight2",
        ""
    ).strip()

    weight3 = request.form.get(
        "weight3",
        ""
    ).strip()

    # -----------------------------------------------------
    # Old filters
    #
    # New dataset does not contain cooking time or
    # difficulty, but we keep these variables temporarily
    # so the current HTML form does not break.
    # -----------------------------------------------------

    difficulty = request.form.get(
        "difficulty",
        ""
    )

    max_time = request.form.get(
        "max_time",
        ""
    )

    # -----------------------------------------------------
    # Build ingredient list
    # -----------------------------------------------------

    user_ingredients = []

    if ingredient1:
        user_ingredients.append(
            ingredient1
        )

    if ingredient2:
        user_ingredients.append(
            ingredient2
        )

    if ingredient3:
        user_ingredients.append(
            ingredient3
        )

    # No ingredients entered
    if not user_ingredients:

        flash(
            "Please enter at least one ingredient."
        )

        return redirect(
            url_for(
                "main.home"
            )
        )

    # -----------------------------------------------------
    # Quantity text
    #
    # Recommendation.py currently accepts it for
    # compatibility but does not use it for TF-IDF.
    # -----------------------------------------------------

    quantity_text = " ".join(
        [
            weight1,
            weight2,
            weight3
        ]
    ).strip()

    # -----------------------------------------------------
    # Generate recommendations
    # -----------------------------------------------------

    recommendations = (
        recommender.recommend(
            user_ingredients=user_ingredients,
            quantity_text=quantity_text,
            max_time=max_time,
            difficulty=difficulty,
            top_n=5
        )
    )

    searched_ingredients = ", ".join(
        user_ingredients
    )

    return render_template(
        "results.html",
        ingredients=searched_ingredients,
        recommendations=recommendations,
        t=get_text()
    )


# =========================================================
# ADD RECIPE TO FAVOURITES
# =========================================================

@main.route(
    "/add-favourite",
    methods=["POST"]
)
@login_required
def add_favourite():

    recipe_id = request.form.get(
        "recipe_id"
    )

    recipe_name = request.form.get(
        "recipe_name",
        ""
    ).strip()

    searched_ingredients = request.form.get(
        "searched_ingredients",
        ""
    )

    recipe_image = request.form.get(
        "recipe_image",
        ""
    )

    youtube_search = request.form.get(
        "youtube_search",
        ""
    )

    # New dataset does not provide
    # an original recipe webpage URL.
    recipe_url = request.form.get(
        "recipe_url",
        ""
    )

    # -----------------------------------------------------
    # Validate recipe name
    # -----------------------------------------------------

    if not recipe_name:

        flash(
            "Unable to save this recipe."
        )

        return redirect(
            url_for(
                "main.home"
            )
        )

    # -----------------------------------------------------
    # Prevent duplicate favourite
    # -----------------------------------------------------

    existing_favourite = (
        UserHistory.query
        .filter_by(
            user_id=current_user.id,
            recipe_name=recipe_name
        )
        .first()
    )

    if existing_favourite:

        flash(
            "This recipe is already in your favourites."
        )

        return redirect(
            url_for(
                "main.history"
            )
        )

    # -----------------------------------------------------
    # Save favourite
    # -----------------------------------------------------

    favourite = UserHistory(
        user_id=current_user.id,
        recipe_id=recipe_id,
        recipe_name=recipe_name,
        searched_ingredients=searched_ingredients,
        recipe_image=recipe_image,
        recipe_url=recipe_url,
        youtube_search=youtube_search
    )

    db.session.add(
        favourite
    )

    db.session.commit()

    flash(
        "Recipe added to your favourites."
    )

    return redirect(
        url_for(
            "main.history"
        )
    )


# =========================================================
# REGISTER
# =========================================================

@main.route(
    "/register",
    methods=[
        "GET",
        "POST"
    ]
)
def register():

    # Already logged in
    if current_user.is_authenticated:

        return redirect(
            url_for(
                "main.home"
            )
        )

    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )

        # -------------------------------------------------
        # Basic validation
        # -------------------------------------------------

        if (
            not username
            or
            not email
            or
            not password
        ):

            flash(
                "Please complete all fields."
            )

            return redirect(
                url_for(
                    "main.register"
                )
            )

        # -------------------------------------------------
        # Check existing email
        # -------------------------------------------------

        existing_user = (
            User.query
            .filter_by(
                email=email
            )
            .first()
        )

        if existing_user:

            flash(
                "This email is already registered. "
                "Please login instead."
            )

            return redirect(
                url_for(
                    "main.login"
                )
            )

        # -------------------------------------------------
        # Create account
        # -------------------------------------------------

        new_user = User(
            username=username,
            email=email
        )

        new_user.set_password(
            password
        )

        db.session.add(
            new_user
        )

        db.session.commit()

        flash(
            "Registration successful. Please login."
        )

        return redirect(
            url_for(
                "main.login"
            )
        )

    return render_template(
        "register.html",
        t=get_text()
    )


# =========================================================
# LOGIN
# =========================================================

@main.route(
    "/login",
    methods=[
        "GET",
        "POST"
    ]
)
def login():

    # Already logged in
    if current_user.is_authenticated:

        return redirect(
            url_for(
                "main.home"
            )
        )

    if request.method == "POST":

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )

        user = (
            User.query
            .filter_by(
                email=email
            )
            .first()
        )

        if (
            user
            and
            user.check_password(
                password
            )
        ):

            login_user(
                user
            )

            flash(
                "Login successful."
            )

            return redirect(
                url_for(
                    "main.home"
                )
            )

        flash(
            "Invalid email or password."
        )

        return redirect(
            url_for(
                "main.login"
            )
        )

    return render_template(
        "login.html",
        t=get_text()
    )


# =========================================================
# LOGOUT
# =========================================================

@main.route(
    "/logout"
)
@login_required
def logout():

    logout_user()

    flash(
        "You have been logged out."
    )

    return redirect(
        url_for(
            "main.home"
        )
    )


# =========================================================
# FAVOURITE HISTORY
# =========================================================

@main.route(
    "/history"
)
@login_required
def history():

    favourites = (
        UserHistory.query
        .filter_by(
            user_id=current_user.id
        )
        .order_by(
            UserHistory.saved_at.desc()
        )
        .all()
    )

    return render_template(
        "history.html",
        history=favourites,
        t=get_text()
    )


# =========================================================
# REMOVE FAVOURITE
# =========================================================

@main.route(
    "/remove-favourite/<int:history_id>",
    methods=["POST"]
)
@login_required
def remove_favourite(
    history_id
):

    favourite = (
        UserHistory.query
        .filter_by(
            id=history_id,
            user_id=current_user.id
        )
        .first_or_404()
    )

    db.session.delete(
        favourite
    )

    db.session.commit()

    flash(
        "Recipe removed from your favourites."
    )

    return redirect(
        url_for(
            "main.history"
        )
    )


# =========================================================
# LANGUAGE SWITCH
# =========================================================

@main.route(
    "/language/<lang>"
)
def change_language(
    lang
):

    if lang not in [
        "en",
        "my"
    ]:

        lang = "en"

    session[
        "language"
    ] = lang

    return redirect(
        request.referrer
        or
        url_for(
            "main.home"
        )
    )