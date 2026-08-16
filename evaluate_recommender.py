import pandas as pd

from app.services.recommendation import RecipeRecommender


# =========================================================
# SETTINGS
# =========================================================

TEST_FILE = "data/evaluation_tests.csv"

DATASET_FILE = "data/recipe.csv"


# =========================================================
# LOAD RECOMMENDER
# =========================================================

print("\nLoading CookSmartMM recommendation system...")

recommender = RecipeRecommender(
    dataset_path=DATASET_FILE
)


# =========================================================
# LOAD TEST CASES
# =========================================================

tests = pd.read_csv(TEST_FILE)

print(
    f"Evaluation test cases loaded: {len(tests)}"
)


# =========================================================
# COUNTERS
# =========================================================

top1_correct = 0
top3_correct = 0
top5_correct = 0

results_table = []


# =========================================================
# RUN TESTS
# =========================================================

for index, row in tests.iterrows():

    ingredients = []

    # Ingredient 1
    if pd.notna(row["ingredient1"]):

        value = str(
            row["ingredient1"]
        ).strip()

        if value:
            ingredients.append(value)

    # Ingredient 2
    if pd.notna(row["ingredient2"]):

        value = str(
            row["ingredient2"]
        ).strip()

        if value:
            ingredients.append(value)

    # Ingredient 3
    if pd.notna(row["ingredient3"]):

        value = str(
            row["ingredient3"]
        ).strip()

        if value:
            ingredients.append(value)


    expected_recipe = str(
        row["expected_recipe"]
    ).strip()


    print("\n======================================")
    print(f"TEST {index + 1}")
    print("======================================")

    print(
        "Ingredients:",
        ", ".join(ingredients)
    )

    print(
        "Expected:",
        expected_recipe
    )


    # =====================================================
    # GET TOP 5 RECOMMENDATIONS
    # =====================================================

    recommendations = recommender.recommend(
        user_ingredients=ingredients,
        quantity_text="",
        top_n=5
    )


    # =====================================================
    # GET RECIPE NAMES
    # =====================================================

    recommended_names = []

    for recipe in recommendations:

        recipe_name = str(
            recipe.get(
                "recipe_name",
                ""
            )
        ).strip()

        recommended_names.append(
            recipe_name
        )


    print("\nRecommended:")

    for rank, name in enumerate(
        recommended_names,
        start=1
    ):

        print(
            f"{rank}. {name}"
        )


    # =====================================================
    # CASE-INSENSITIVE COMPARISON
    # =====================================================

    expected_lower = (
        expected_recipe.lower()
    )

    recommended_lower = [
        name.lower()
        for name in recommended_names
    ]


    # =====================================================
    # TOP-1
    # =====================================================

    top1 = (
        expected_lower
        in recommended_lower[:1]
    )

    if top1:
        top1_correct += 1


    # =====================================================
    # TOP-3
    # =====================================================

    top3 = (
        expected_lower
        in recommended_lower[:3]
    )

    if top3:
        top3_correct += 1


    # =====================================================
    # TOP-5
    # =====================================================

    top5 = (
        expected_lower
        in recommended_lower[:5]
    )

    if top5:
        top5_correct += 1


    # =====================================================
    # SAVE TEST RESULT
    # =====================================================

    results_table.append({

        "ingredients":
            ", ".join(ingredients),

        "expected_recipe":
            expected_recipe,

        "rank_1":
            recommended_names[0]
            if len(recommended_names) > 0
            else "",

        "rank_2":
            recommended_names[1]
            if len(recommended_names) > 1
            else "",

        "rank_3":
            recommended_names[2]
            if len(recommended_names) > 2
            else "",

        "rank_4":
            recommended_names[3]
            if len(recommended_names) > 3
            else "",

        "rank_5":
            recommended_names[4]
            if len(recommended_names) > 4
            else "",

        "top1_correct":
            top1,

        "top3_correct":
            top3,

        "top5_correct":
            top5
    })


# =========================================================
# CALCULATE ACCURACY
# =========================================================

total_tests = len(tests)


if total_tests > 0:

    top1_accuracy = (
        top1_correct
        /
        total_tests
        *
        100
    )

    top3_accuracy = (
        top3_correct
        /
        total_tests
        *
        100
    )

    top5_accuracy = (
        top5_correct
        /
        total_tests
        *
        100
    )

else:

    top1_accuracy = 0
    top3_accuracy = 0
    top5_accuracy = 0


# =========================================================
# PRINT FINAL RESULTS
# =========================================================

print("\n\n")
print("========================================")
print("COOKSMARTMM RECOMMENDATION EVALUATION")
print("========================================")

print(
    f"Total Test Cases : {total_tests}"
)

print()

print(
    f"Top-1 Correct    : "
    f"{top1_correct}/{total_tests}"
)

print(
    f"Top-1 Accuracy   : "
    f"{top1_accuracy:.2f}%"
)

print()

print(
    f"Top-3 Correct    : "
    f"{top3_correct}/{total_tests}"
)

print(
    f"Top-3 Accuracy   : "
    f"{top3_accuracy:.2f}%"
)

print()

print(
    f"Top-5 Correct    : "
    f"{top5_correct}/{total_tests}"
)

print(
    f"Top-5 Accuracy   : "
    f"{top5_accuracy:.2f}%"
)

print("========================================")


# =========================================================
# SAVE DETAILED RESULTS
# =========================================================

results_df = pd.DataFrame(
    results_table
)

results_df.to_csv(
    "data/evaluation_results.csv",
    index=False
)

print(
    "\nDetailed results saved to:"
)

print(
    "data/evaluation_results.csv"
)