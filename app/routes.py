import pandas as pd
import re

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

from app import db
from app.models import User, UserHistory
from app.services.recommendation import RecipeRecommender


main = Blueprint("main", __name__)

# Load recommendation system once
recommender = RecipeRecommender()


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
    return render_template(
        "index.html",
        ingredient_suggestions=INGREDIENT_LIST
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

    if current_user.is_authenticated:
        for recipe in recommendations:
            history = UserHistory(
                user_id=current_user.id,
                searched_ingredients=searched_ingredients,
                recommended_recipe_name=recipe["recipe_name"]
            )
            db.session.add(history)

        db.session.commit()

    return render_template(
        "results.html",
        ingredients=searched_ingredients,
        recommendations=recommendations
    )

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

        new_user = User(
            username=username,
            email=email
        )
        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful. Please login.")
        return redirect(url_for("main.login"))

    return render_template("register.html")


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

    return render_template("login.html")


@main.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for("main.home"))


@main.route("/history")
@login_required
def history():
    user_history = UserHistory.query.filter_by(
        user_id=current_user.id
    ).order_by(
        UserHistory.searched_at.desc()
    ).all()

    return render_template("history.html", history=user_history)


