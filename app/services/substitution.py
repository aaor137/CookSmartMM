SUBSTITUTES = {
    "butter": ["oil", "margarine"],
    "milk": ["soy milk", "coconut milk", "almond milk"],
    "cream": ["milk", "coconut milk"],
    "egg": ["banana", "yogurt"],
    "sugar": ["honey", "brown sugar"],
    "brown sugar": ["white sugar", "honey"],
    "soy sauce": ["fish sauce", "salt"],
    "fish sauce": ["soy sauce", "salt"],
    "lime juice": ["lemon juice", "vinegar"],
    "lemon juice": ["lime juice", "vinegar"],
    "garlic": ["garlic powder"],
    "onion": ["spring onion", "shallot"],
    "tomato": ["tomato paste", "canned tomato"],
    "chicken": ["tofu", "mushroom"],
    "beef": ["chicken", "mushroom"],
    "pork": ["chicken", "tofu"],
    "rice noodles": ["egg noodles", "rice"],
    "peanut": ["cashew", "sesame seed"],
    "sesame oil": ["vegetable oil"],
    "olive oil": ["vegetable oil"],
}


def get_substitutes(missing_ingredients):
    suggestions = {}

    for ingredient in missing_ingredients:
        ingredient = ingredient.lower().strip()

        if ingredient in SUBSTITUTES:
            suggestions[ingredient] = SUBSTITUTES[ingredient]

    return suggestions