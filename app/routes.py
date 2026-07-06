import pandas as pd
import re

from flask import Blueprint, render_template, request, redirect, session, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

from app import db
from app.models import User, UserHistory
from app.services.recommendation import RecipeRecommender
from app.translations import translations


main = Blueprint("main", __name__)

# Load recommendation system once
recommender = RecipeRecommender()


def get_text():
    language = session.get("language", "en")

    if language not in translations:
        language = "en"

    return translations[language]


def load_ingredient_list():
    df = pd.read_csv("data/cleaned_recipes.csv")

    suggestions = set()

    common_words = {
        "cup", "cups", "tablespoon", "tablespoons", "teaspoon", "teaspoons",
        "tbsp", "tsp", "pound", "pounds", "ounce", "ounces", "oz",
        "gram", "grams", "g", "kg", "ml", "liter", "liters",
        "chopped", "sliced", "diced", "minced", "fresh", "ground",
        "large", "small", "medium", "to", "taste", "salt", "pepper"
    }

    for ingredients in df["cleaned_ingredients"].dropna():
        parts = str(ingredients).split(",")

        for part in parts:
            part = part.strip().lower()
            part = re.sub(r"[^a-zA-Z\s]", " ", part)
            words = part.split()

            clean_words = [
                word for word in words
                if word not in common_words and len(word) > 2
            ]

            if clean_words:
                ingredient_name = " ".join(clean_words[-2:])
                suggestions.add(ingredient_name)

    return sorted(list(suggestions))


INGREDIENT_LIST = load_ingredient_list()


@main.route("/")
def home():
    history_recommendations = []

    if current_user.is_authenticated:
        user_history = UserHistory.query.filter_by(
            user_id=current_user.id
        ).order_by(
            UserHistory.saved_at.desc()
        ).limit(5).all()

        history_recommendations = recommender.recommend_from_history(
            user_history,
            top_n=4
        )

    return render_template(
        "index.html",
        ingredient_suggestions=INGREDIENT_LIST,
        history_recommendations=history_recommendations,
        t=get_text()
    )


@main.route("/recommend", methods=["POST"])
def recommend():
    ingredient1 = request.form.get("ingredient1", "").strip().lower()
    ingredient2 = request.form.get("ingredient2", "").strip().lower()
    ingredient3 = request.form.get("ingredient3", "").strip().lower()

    weight1 = request.form.get("weight1", "").strip().lower()
    weight2 = request.form.get("weight2", "").strip().lower()
    weight3 = request.form.get("weight3", "").strip().lower()

    difficulty = request.form.get("difficulty")
    max_time = request.form.get("max_time")

    user_ingredients = []

    if ingredient1:
        user_ingredients.append(ingredient1)

    if ingredient2:
        user_ingredients.append(ingredient2)

    if ingredient3:
        user_ingredients.append(ingredient3)

    quantity_text = f"{weight1} {weight2} {weight3}"

    recommendations = recommender.recommend(
        user_ingredients=user_ingredients,
        quantity_text=quantity_text,
        max_time=max_time,
        difficulty=difficulty
    )

    searched_ingredients = ", ".join(user_ingredients)

    return render_template(
        "results.html",
        ingredients=searched_ingredients,
        recommendations=recommendations,
        t=get_text()
    )


@main.route("/add-favourite", methods=["POST"])
@login_required
def add_favourite():
    recipe_id = request.form.get("recipe_id")
    recipe_name = request.form.get("recipe_name")
    searched_ingredients = request.form.get("searched_ingredients")
    recipe_image = request.form.get("recipe_image")
    recipe_url = request.form.get("recipe_url")
    youtube_search = request.form.get("youtube_search")

    existing_favourite = UserHistory.query.filter_by(
        user_id=current_user.id,
        recipe_name=recipe_name
    ).first()

    if existing_favourite:
        flash("This recipe is already in your favourites.")
        return redirect(url_for("main.history"))

    favourite = UserHistory(
        user_id=current_user.id,
        recipe_id=recipe_id,
        recipe_name=recipe_name,
        searched_ingredients=searched_ingredients,
        recipe_image=recipe_image,
        recipe_url=recipe_url,
        youtube_search=youtube_search
    )

    db.session.add(favourite)
    db.session.commit()

    flash("Recipe added to your favourites.")
    return redirect(url_for("main.history"))


@main.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("This email is already registered. Please login instead.")
            return redirect(url_for("main.login"))

        new_user = User(username=username, email=email)
        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful. Please login.")
        return redirect(url_for("main.login"))

    return render_template("register.html", t=get_text())


@main.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            flash("Login successful.")
            return redirect(url_for("main.home"))

        flash("Invalid email or password.")
        return redirect(url_for("main.login"))

    return render_template("login.html", t=get_text())


@main.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for("main.home"))


@main.route("/history")
@login_required
def history():
    favourites = UserHistory.query.filter_by(
        user_id=current_user.id
    ).order_by(
        UserHistory.saved_at.desc()
    ).all()

    return render_template(
        "history.html",
        history=favourites,
        t=get_text()
    )


@main.route("/remove-favourite/<int:history_id>", methods=["POST"])
@login_required
def remove_favourite(history_id):
    favourite = UserHistory.query.filter_by(
        id=history_id,
        user_id=current_user.id
    ).first_or_404()

    db.session.delete(favourite)
    db.session.commit()

    flash("Recipe removed from your favourites.")
    return redirect(url_for("main.history"))


@main.route("/language/<lang>")
def change_language(lang):
    if lang not in ["en", "my"]:
        lang = "en"

    session["language"] = lang
    return redirect(request.referrer or url_for("main.home"))