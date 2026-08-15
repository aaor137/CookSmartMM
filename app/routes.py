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
    flash,
    jsonify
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
# INGREDIENT WORDS TO REMOVE FROM AUTOCOMPLETE
# =========================================================

AUTOCOMPLETE_NOISE_WORDS = {

    # Measurements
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
    "lb",
    "lbs",

    "ounce",
    "ounces",
    "oz",

    "gram",
    "grams",
    "kg",
    "ml",
    "liter",
    "liters",

    # Packaging
    "package",
    "packages",
    "packet",
    "packets",
    "can",
    "cans",
    "jar",
    "jars",

    # Approximation
    "about",
    "approximately",

    # Size
    "large",
    "small",
    "medium",

    # Preparation
    "chopped",
    "sliced",
    "diced",
    "minced",
    "crushed",
    "peeled",
    "seeded",
    "rinsed",
    "drained",
    "halved",
    "quartered",
    "cut",
    "divided",
    "grated",
    "shredded",

    "finely",
    "thinly",
    "roughly",

    # Other unnecessary words
    "optional",
    "taste",
    "needed",
    "desired"
}


# =========================================================
# CLEAN ONE INGREDIENT FOR AUTOCOMPLETE
# =========================================================

def clean_ingredient_for_suggestion(
    ingredient
):

    if pd.isna(ingredient):
        return ""

    ingredient = str(
        ingredient
    ).lower().strip()

    if not ingredient:
        return ""

    # -----------------------------------------------------
    # Remove fractions such as:
    # 1/2
    # 2 1/2
    # -----------------------------------------------------

    ingredient = re.sub(
        r"\b\d+\s+\d+/\d+\b",
        " ",
        ingredient
    )

    ingredient = re.sub(
        r"\b\d+/\d+\b",
        " ",
        ingredient
    )

    # -----------------------------------------------------
    # Remove normal numbers
    # -----------------------------------------------------

    ingredient = re.sub(
        r"\b\d+(?:\.\d+)?\b",
        " ",
        ingredient
    )

    # -----------------------------------------------------
    # Remove punctuation
    # Keep hyphen because some food names use it
    # -----------------------------------------------------

    ingredient = re.sub(
        r"[^a-zA-Z\s-]",
        " ",
        ingredient
    )

    ingredient = re.sub(
        r"\s+",
        " ",
        ingredient
    ).strip()

    # -----------------------------------------------------
    # Remove unwanted words
    # -----------------------------------------------------

    cleaned_words = []

    for word in ingredient.split():

        if (
            word not in AUTOCOMPLETE_NOISE_WORDS
            and len(word) > 1
        ):

            cleaned_words.append(
                word
            )

    ingredient = " ".join(
        cleaned_words
    ).strip()

    # -----------------------------------------------------
    # Remove some trailing preparation expressions
    # -----------------------------------------------------

    ingredient = re.sub(
        r"\s+to\s+serve$",
        "",
        ingredient
    )

    ingredient = re.sub(
        r"\s+for\s+serving$",
        "",
        ingredient
    )

    ingredient = ingredient.strip()

    return ingredient


# =========================================================
# PARSE INGREDIENT FIELD
# =========================================================

def parse_dataset_ingredients(
    value
):
    """
    The dataset may contain Ingredients in formats such as:

    ['chicken breast', 'onion', 'garlic']

    or:

    chicken breast, onion, garlic
    """

    if pd.isna(value):
        return []

    value = str(
        value
    ).strip()

    if not value:
        return []

    # -----------------------------------------------------
    # First try Python-style list
    # -----------------------------------------------------

    try:

        parsed = ast.literal_eval(
            value
        )

        if isinstance(
            parsed,
            list
        ):

            return [
                str(item)
                for item in parsed
                if str(item).strip()
            ]

    except (
        ValueError,
        SyntaxError
    ):

        pass

    # -----------------------------------------------------
    # Fall back to comma / semicolon separation
    # -----------------------------------------------------

    return [
        item.strip()
        for item in re.split(
            r"[,;|]",
            value
        )
        if item.strip()
    ]


# =========================================================
# LOAD INGREDIENT VOCABULARY
# =========================================================

def load_ingredient_list():

    df = pd.read_csv(
        "data/recipe.csv"
    )

    suggestions = set()

    # -----------------------------------------------------
    # Prefer original Ingredients column.
    #
    # This preserves ingredient boundaries better than
    # Cleaned_Ingredients.
    # -----------------------------------------------------

    if "Ingredients" in df.columns:

        ingredient_column = (
            "Ingredients"
        )

    elif "Cleaned_Ingredients" in df.columns:

        ingredient_column = (
            "Cleaned_Ingredients"
        )

    else:

        print(
            "WARNING: No ingredient column found."
        )

        return []

    # -----------------------------------------------------
    # Process every recipe
    # -----------------------------------------------------

    for value in df[
        ingredient_column
    ].dropna():

        ingredient_items = (
            parse_dataset_ingredients(
                value
            )
        )

        for ingredient in ingredient_items:

            cleaned = (
                clean_ingredient_for_suggestion(
                    ingredient
                )
            )

            if not cleaned:
                continue

            word_count = len(
                cleaned.split()
            )

            # -------------------------------------------------
            # Keep useful ingredient phrases.
            #
            # Examples:
            # chicken
            # chicken breast
            # boneless chicken breast
            # coconut milk
            # rice noodles
            #
            # Reject very long descriptions.
            # -------------------------------------------------

            if (
                1
                <= word_count
                <= 5
            ):

                suggestions.add(
                    cleaned
                )

            # -------------------------------------------------
            # Also extract useful shorter phrases when possible.
            #
            # Example:
            #
            # skinless boneless chicken breast
            #
            # also contributes:
            # chicken breast
            # -------------------------------------------------

            words = cleaned.split()

            if len(words) >= 2:

                # Last two words
                last_two = " ".join(
                    words[-2:]
                )

                if len(
                    last_two.split()
                ) <= 2:

                    suggestions.add(
                        last_two
                    )

            if len(words) >= 3:

                # Last three words
                last_three = " ".join(
                    words[-3:]
                )

                if len(
                    last_three.split()
                ) <= 3:

                    suggestions.add(
                        last_three
                    )

    # -----------------------------------------------------
    # Final cleanup
    # -----------------------------------------------------

    ingredient_list = sorted(
        item
        for item in suggestions
        if item
        and len(item) >= 2
    )

    print(
        "Ingredient suggestions loaded:",
        len(ingredient_list)
    )

    return ingredient_list


# =========================================================
# LOAD ONCE WHEN FLASK STARTS
# =========================================================

INGREDIENT_LIST = (
    load_ingredient_list()
)


# =========================================================
# INGREDIENT AUTOCOMPLETE API
# =========================================================

@main.route(
    "/ingredient-suggestions"
)
def ingredient_suggestions():

    query = request.args.get(
        "q",
        ""
    ).strip().lower()

    # -----------------------------------------------------
    # Require at least two characters
    # -----------------------------------------------------

    if len(query) < 2:

        return jsonify([])

    exact_matches = []
    starts_with_matches = []
    word_matches = []
    contains_matches = []

    # -----------------------------------------------------
    # SEARCH DATABASE INGREDIENT VOCABULARY
    # -----------------------------------------------------

    for ingredient in INGREDIENT_LIST:

        ingredient_lower = (
            ingredient
            .lower()
            .strip()
        )

        # -------------------------------------------------
        # 1. Exact match
        #
        # chicken
        # -------------------------------------------------

        if ingredient_lower == query:

            exact_matches.append(
                ingredient
            )

            continue

        # -------------------------------------------------
        # 2. Starts with typed letters
        #
        # chi:
        # chicken
        # chicken breast
        # chicken thighs
        # -------------------------------------------------

        if ingredient_lower.startswith(
            query
        ):

            starts_with_matches.append(
                ingredient
            )

            continue

        # -------------------------------------------------
        # 3. Any ingredient word starts with query
        #
        # chi:
        # boneless chicken breast
        # -------------------------------------------------

        words = (
            ingredient_lower
            .split()
        )

        if any(
            word.startswith(query)
            for word in words
        ):

            word_matches.append(
                ingredient
            )

            continue

        # -------------------------------------------------
        # 4. Partial match
        # -------------------------------------------------

        if query in ingredient_lower:

            contains_matches.append(
                ingredient
            )

    # -----------------------------------------------------
    # SORT BEST MATCHES
    # -----------------------------------------------------

    starts_with_matches.sort(
        key=lambda item: (
            len(item.split()),
            len(item),
            item
        )
    )

    word_matches.sort(
        key=lambda item: (
            len(item.split()),
            len(item),
            item
        )
    )

    contains_matches.sort(
        key=lambda item: (
            len(item.split()),
            len(item),
            item
        )
    )

    # -----------------------------------------------------
    # COMBINE RESULTS
    # -----------------------------------------------------

    results = (
        exact_matches
        +
        starts_with_matches
        +
        word_matches
        +
        contains_matches
    )

    # -----------------------------------------------------
    # REMOVE DUPLICATES WHILE KEEPING ORDER
    # -----------------------------------------------------

    results = list(
        dict.fromkeys(
            results
        )
    )

    # -----------------------------------------------------
    # SHOW BEST 15
    # -----------------------------------------------------

    return jsonify(
        results[:15]
    )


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

        # Keeping this temporarily in case
        # other frontend code still uses it.
        ingredient_suggestions=(
            INGREDIENT_LIST
        ),

        history_recommendations=(
            history_recommendations
        ),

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

    ingredient1 = (
        request.form.get(
            "ingredient1",
            ""
        )
        .strip()
        .lower()
    )

    ingredient2 = (
        request.form.get(
            "ingredient2",
            ""
        )
        .strip()
        .lower()
    )

    ingredient3 = (
        request.form.get(
            "ingredient3",
            ""
        )
        .strip()
        .lower()
    )

    # -----------------------------------------------------
    # QUANTITY
    # -----------------------------------------------------

    weight1 = (
        request.form.get(
            "weight1",
            ""
        )
        .strip()
    )

    weight2 = (
        request.form.get(
            "weight2",
            ""
        )
        .strip()
    )

    weight3 = (
        request.form.get(
            "weight3",
            ""
        )
        .strip()
    )

    # -----------------------------------------------------
    # BUILD USER INGREDIENT LIST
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

    # -----------------------------------------------------
    # VALIDATION
    # -----------------------------------------------------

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
    # QUANTITY TEXT
    #
    # Kept because your form still contains quantities.
    # -----------------------------------------------------

    quantity_text = " ".join(
        [
            weight1,
            weight2,
            weight3
        ]
    ).strip()

    # -----------------------------------------------------
    # RECOMMEND
    # -----------------------------------------------------

    recommendations = (
        recommender.recommend(
            user_ingredients=(
                user_ingredients
            ),
            quantity_text=(
                quantity_text
            ),
            top_n=5
        )
    )

    searched_ingredients = (
        ", ".join(
            user_ingredients
        )
    )

    return render_template(
        "results.html",
        ingredients=(
            searched_ingredients
        ),
        recommendations=(
            recommendations
        ),
        t=get_text()
    )


# =========================================================
# ADD TO FAVOURITES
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

    recipe_name = (
        request.form.get(
            "recipe_name",
            ""
        )
        .strip()
    )

    searched_ingredients = (
        request.form.get(
            "searched_ingredients",
            ""
        )
    )

    recipe_image = (
        request.form.get(
            "recipe_image",
            ""
        )
    )

    youtube_search = (
        request.form.get(
            "youtube_search",
            ""
        )
    )

    recipe_url = (
        request.form.get(
            "recipe_url",
            ""
        )
    )

    # -----------------------------------------------------
    # VALIDATION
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
    # PREVENT DUPLICATE
    # -----------------------------------------------------

    existing_favourite = (
        UserHistory.query
        .filter_by(
            user_id=(
                current_user.id
            ),
            recipe_name=(
                recipe_name
            )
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
    # SAVE
    # -----------------------------------------------------

    favourite = UserHistory(
        user_id=current_user.id,
        recipe_id=recipe_id,
        recipe_name=recipe_name,
        searched_ingredients=(
            searched_ingredients
        ),
        recipe_image=recipe_image,
        recipe_url=recipe_url,
        youtube_search=(
            youtube_search
        )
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

    if current_user.is_authenticated:

        return redirect(
            url_for(
                "main.home"
            )
        )

    if request.method == "POST":

        username = (
            request.form.get(
                "username",
                ""
            )
            .strip()
        )

        email = (
            request.form.get(
                "email",
                ""
            )
            .strip()
            .lower()
        )

        password = (
            request.form.get(
                "password",
                ""
            )
        )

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

    if current_user.is_authenticated:

        return redirect(
            url_for(
                "main.home"
            )
        )

    if request.method == "POST":

        email = (
            request.form.get(
                "email",
                ""
            )
            .strip()
            .lower()
        )

        password = (
            request.form.get(
                "password",
                ""
            )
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
# HISTORY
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