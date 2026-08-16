import pandas as pd


DATASET_PATH = "data/recipe.csv"


myanmar_recipes = [
    {
        "Title": "Mohinga",
        "Ingredients": (
            "rice noodles, fish, lemongrass, onion, garlic, ginger, "
            "fish sauce, chickpea flour, turmeric, boiled egg, banana stem"
        ),
        "Instructions": (
            "Cook the fish until tender and remove the bones. "
            "Prepare a broth with lemongrass, onion, garlic, ginger and turmeric. "
            "Add the fish and chickpea flour and simmer until slightly thick. "
            "Cook the rice noodles separately and serve with the hot fish broth."
        ),
        "Image_Name": "mohinga",
        "Cleaned_Ingredients": (
            "rice noodles fish lemongrass onion garlic ginger "
            "fish sauce chickpea flour turmeric egg banana stem"
        )
    },

    {
        "Title": "Myanmar Tea Leaf Salad",
        "Ingredients": (
            "fermented tea leaves, cabbage, tomato, garlic, roasted peanuts, "
            "sesame seeds, fried beans, lime juice, fish sauce, oil"
        ),
        "Instructions": (
            "Slice the cabbage and tomatoes. Mix them with fermented tea leaves, "
            "peanuts, sesame seeds, fried beans and garlic. "
            "Season with lime juice, fish sauce and oil."
        ),
        "Image_Name": "myanmar-tea-leaf-salad",
        "Cleaned_Ingredients": (
            "fermented tea leaves cabbage tomato garlic peanut "
            "sesame fried beans lime fish sauce oil"
        )
    },

    {
        "Title": "Shan Noodles",
        "Ingredients": (
            "rice noodles, chicken, tomato, garlic, onion, soy sauce, "
            "fish sauce, chili, peanuts, spring onion"
        ),
        "Instructions": (
            "Cook the rice noodles. Cook chicken with garlic, onion and tomato. "
            "Season with soy sauce and fish sauce. "
            "Serve over noodles and garnish with peanuts, chili and spring onion."
        ),
        "Image_Name": "shan-noodles",
        "Cleaned_Ingredients": (
            "rice noodles chicken tomato garlic onion soy sauce "
            "fish sauce chili peanut spring onion"
        )
    },

    {
        "Title": "Ohn No Khao Swe",
        "Ingredients": (
            "egg noodles, chicken, coconut milk, onion, garlic, ginger, "
            "turmeric, chickpea flour, fish sauce, boiled egg, lime"
        ),
        "Instructions": (
            "Cook onion, garlic and ginger with turmeric. Add chicken and cook. "
            "Add coconut milk and chickpea flour mixture. Simmer until creamy. "
            "Serve with noodles, boiled egg and lime."
        ),
        "Image_Name": "ohn-no-khao-swe",
        "Cleaned_Ingredients": (
            "egg noodles chicken coconut milk onion garlic ginger "
            "turmeric chickpea flour fish sauce egg lime"
        )
    },

    {
        "Title": "Myanmar Chicken Curry",
        "Ingredients": (
            "chicken, onion, garlic, ginger, turmeric, chili powder, "
            "fish sauce, cooking oil, tomato"
        ),
        "Instructions": (
            "Marinate chicken with turmeric and fish sauce. "
            "Cook onion, garlic and ginger in oil. Add tomato and chili powder. "
            "Add chicken and cook slowly until tender."
        ),
        "Image_Name": "myanmar-chicken-curry",
        "Cleaned_Ingredients": (
            "chicken onion garlic ginger turmeric chili fish sauce oil tomato"
        )
    },

    {
        "Title": "Nan Gyi Thoke",
        "Ingredients": (
            "thick rice noodles, chicken, onion, garlic, chickpea flour, "
            "fish sauce, chili oil, boiled egg, lime, coriander"
        ),
        "Instructions": (
            "Cook the noodles and drain. Prepare chicken curry with onion and garlic. "
            "Mix noodles with chicken curry, chickpea flour, fish sauce and chili oil. "
            "Serve with boiled egg, lime and coriander."
        ),
        "Image_Name": "nan-gyi-thoke",
        "Cleaned_Ingredients": (
            "rice noodles chicken onion garlic chickpea flour "
            "fish sauce chili oil egg lime coriander"
        )
    },
    {
    "Title": "Kyay Oh",
    "Ingredients": (
        "rice noodles, pork, pork meatballs, egg, garlic, "
        "spring onion, fish sauce, soy sauce, pepper, broth"
    ),
    "Instructions": (
        "Prepare a clear broth and season with fish sauce and soy sauce. "
        "Cook the rice noodles, pork and meatballs separately. "
        "Place noodles in a bowl, add pork, meatballs and egg, "
        "then pour over the hot broth. Garnish with garlic and spring onion."
    ),
    "Image_Name": "kyay-oh",
    "Cleaned_Ingredients": (
        "rice noodles pork meatballs egg garlic spring onion "
        "fish sauce soy sauce pepper broth"
    )
},

{
    "Title": "Samosa Thoke",
    "Ingredients": (
        "samosa, cabbage, onion, tomato, chickpea, tamarind, "
        "lime, chili, coriander, fish sauce"
    ),
    "Instructions": (
        "Cut the samosas into bite-sized pieces. "
        "Mix with shredded cabbage, onion, tomato and chickpeas. "
        "Season with tamarind, lime, chili and fish sauce. "
        "Garnish with coriander before serving."
    ),
    "Image_Name": "samosa-thoke",
    "Cleaned_Ingredients": (
        "samosa cabbage onion tomato chickpea tamarind lime "
        "chili coriander fish sauce"
    )
},

{
    "Title": "Ginger Salad",
    "Ingredients": (
        "pickled ginger, cabbage, tomato, peanuts, sesame seeds, "
        "fried garlic, lime juice, fish sauce, oil"
    ),
    "Instructions": (
        "Slice the cabbage and tomato. "
        "Mix with pickled ginger, peanuts, sesame seeds and fried garlic. "
        "Season with lime juice, fish sauce and oil."
    ),
    "Image_Name": "ginger-salad",
    "Cleaned_Ingredients": (
        "pickled ginger cabbage tomato peanut sesame fried garlic "
        "lime fish sauce oil"
    )
},

{
    "Title": "Burmese Tomato Salad",
    "Ingredients": (
        "tomato, onion, peanuts, sesame seeds, garlic, lime juice, "
        "fish sauce, chili, coriander"
    ),
    "Instructions": (
        "Slice tomatoes and onions. "
        "Add crushed peanuts, sesame seeds and garlic. "
        "Season with lime juice, fish sauce and chili. "
        "Mix gently and garnish with coriander."
    ),
    "Image_Name": "burmese-tomato-salad",
    "Cleaned_Ingredients": (
        "tomato onion peanut sesame garlic lime fish sauce chili coriander"
    )
},

{
    "Title": "Burmese Egg Curry",
    "Ingredients": (
        "boiled eggs, onion, tomato, garlic, ginger, turmeric, "
        "chili powder, fish sauce, oil"
    ),
    "Instructions": (
        "Fry boiled eggs lightly in oil with turmeric. "
        "Cook onion, garlic and ginger until fragrant. "
        "Add tomato and chili powder, then simmer into a thick sauce. "
        "Add the eggs and cook for several more minutes."
    ),
    "Image_Name": "burmese-egg-curry",
    "Cleaned_Ingredients": (
        "egg onion tomato garlic ginger turmeric chili fish sauce oil"
    )
},

{
    "Title": "Burmese Pork Curry",
    "Ingredients": (
        "pork, onion, garlic, ginger, turmeric, chili powder, "
        "fish sauce, tomato, oil"
    ),
    "Instructions": (
        "Cook onion, garlic and ginger in oil. "
        "Add turmeric, chili powder and tomato. "
        "Add pork and fish sauce, then cook slowly until the pork is tender "
        "and coated in a rich curry sauce."
    ),
    "Image_Name": "burmese-pork-curry",
    "Cleaned_Ingredients": (
        "pork onion garlic ginger turmeric chili fish sauce tomato oil"
    )
},

{
    "Title": "Burmese Fish Curry",
    "Ingredients": (
        "fish, onion, garlic, ginger, tomato, turmeric, chili, "
        "fish sauce, oil"
    ),
    "Instructions": (
        "Season fish with turmeric and fish sauce. "
        "Cook onion, garlic, ginger and tomato in oil. "
        "Add chili and the fish, then simmer gently until cooked through."
    ),
    "Image_Name": "burmese-fish-curry",
    "Cleaned_Ingredients": (
        "fish onion garlic ginger tomato turmeric chili fish sauce oil"
    )
},

{
    "Title": "Burmese Pumpkin Curry",
    "Ingredients": (
        "pumpkin, onion, garlic, turmeric, chili, fish sauce, oil"
    ),
    "Instructions": (
        "Cook onion and garlic in oil with turmeric. "
        "Add pumpkin and a small amount of water. "
        "Season with fish sauce and chili, then simmer until the pumpkin is tender."
    ),
    "Image_Name": "burmese-pumpkin-curry",
    "Cleaned_Ingredients": (
        "pumpkin onion garlic turmeric chili fish sauce oil"
    )
},

{
    "Title": "Khao Swe Thoke",
    "Ingredients": (
        "egg noodles, chicken, cabbage, onion, garlic, chili oil, "
        "fish sauce, lime, egg, coriander"
    ),
    "Instructions": (
        "Cook the egg noodles and drain. "
        "Mix with cooked chicken, shredded cabbage, onion and garlic. "
        "Season with chili oil, fish sauce and lime. "
        "Add boiled egg and coriander before serving."
    ),
    "Image_Name": "khao-swe-thoke",
    "Cleaned_Ingredients": (
        "egg noodles chicken cabbage onion garlic chili oil "
        "fish sauce lime egg coriander"
    )
},

{
    "Title": "Mont Di",
    "Ingredients": (
        "rice noodles, fish, onion, garlic, lemongrass, chili, "
        "fish sauce, banana stem, lime"
    ),
    "Instructions": (
        "Prepare a seasoned fish broth with onion, garlic and lemongrass. "
        "Cook rice noodles separately. "
        "Serve noodles with fish broth, banana stem, chili and lime."
    ),
    "Image_Name": "mont-di",
    "Cleaned_Ingredients": (
        "rice noodles fish onion garlic lemongrass chili "
        "fish sauce banana stem lime"
    )
},

{
    "Title": "Rakhine Mont Di",
    "Ingredients": (
        "rice noodles, fish, fish paste, chili, garlic, onion, "
        "lemongrass, lime, coriander"
    ),
    "Instructions": (
        "Prepare a spicy fish broth with fish paste, garlic, onion and lemongrass. "
        "Cook rice noodles and place them in a bowl. "
        "Pour over the broth and add chili, lime and coriander."
    ),
    "Image_Name": "rakhine-mont-di",
    "Cleaned_Ingredients": (
        "rice noodles fish fish paste chili garlic onion "
        "lemongrass lime coriander"
    )
},

{
    "Title": "Burmese Coconut Rice",
    "Ingredients": (
        "rice, coconut milk, onion, salt, oil"
    ),
    "Instructions": (
        "Wash the rice and place it in a pot with coconut milk and water. "
        "Add sliced onion, salt and a small amount of oil. "
        "Cook until the rice is soft and fragrant."
    ),
    "Image_Name": "burmese-coconut-rice",
    "Cleaned_Ingredients": (
        "rice coconut milk onion salt oil"
    )
},

{
    "Title": "Dan Bauk",
    "Ingredients": (
        "rice, chicken, yogurt, onion, garlic, ginger, turmeric, "
        "cinnamon, cardamom, cloves, raisins, cashews"
    ),
    "Instructions": (
        "Marinate chicken with yogurt, garlic, ginger and spices. "
        "Cook the chicken until tender. "
        "Cook the rice with aromatic spices and combine with the chicken. "
        "Garnish with raisins and cashews."
    ),
    "Image_Name": "dan-bauk",
    "Cleaned_Ingredients": (
        "rice chicken yogurt onion garlic ginger turmeric cinnamon "
        "cardamom cloves raisins cashew"
    )
},

{
    "Title": "Htamane",
    "Ingredients": (
        "glutinous rice, coconut, peanuts, sesame seeds, ginger, oil, salt"
    ),
    "Instructions": (
        "Cook glutinous rice until soft. "
        "Mix continuously with oil, ginger, coconut, peanuts and sesame seeds. "
        "Continue stirring until sticky and evenly combined."
    ),
    "Image_Name": "htamane",
    "Cleaned_Ingredients": (
        "glutinous rice coconut peanut sesame ginger oil salt"
    )
},

{
    "Title": "Shwe Yin Aye",
    "Ingredients": (
        "coconut milk, agar jelly, sticky rice, bread, sago, "
        "sugar, ice"
    ),
    "Instructions": (
        "Prepare agar jelly and cook the sago. "
        "Place jelly, sticky rice, bread and sago in a bowl. "
        "Pour over sweetened coconut milk and serve with ice."
    ),
    "Image_Name": "shwe-yin-aye",
    "Cleaned_Ingredients": (
        "coconut milk agar jelly sticky rice bread sago sugar ice"
    )
},

{
    "Title": "Sanwin Makin",
    "Ingredients": (
        "semolina, coconut milk, sugar, butter, eggs, sesame seeds"
    ),
    "Instructions": (
        "Mix semolina with coconut milk, sugar, butter and eggs. "
        "Cook the mixture until thick. "
        "Transfer to a baking dish, sprinkle with sesame seeds and bake until golden."
    ),
    "Image_Name": "sanwin-makin",
    "Cleaned_Ingredients": (
        "semolina coconut milk sugar butter egg sesame"
    )
},
{
    "Title": "Tofu Nway",
    "Ingredients": (
        "chickpea flour, rice noodles, chicken, garlic, chili oil, "
        "soy sauce, peanuts, coriander, spring onion"
    ),
    "Instructions": (
        "Prepare a warm chickpea tofu mixture and cook the rice noodles. "
        "Place the noodles in a bowl and pour the warm tofu mixture over them. "
        "Add chicken, garlic, chili oil and soy sauce. "
        "Garnish with peanuts, coriander and spring onion."
    ),
    "Image_Name": "tofu-nway",
    "Cleaned_Ingredients": (
        "chickpea flour rice noodles chicken garlic chili oil "
        "soy sauce peanut coriander spring onion"
    )
},

{
    "Title": "Shan Tofu Salad",
    "Ingredients": (
        "chickpea tofu, cabbage, garlic, peanuts, sesame seeds, "
        "chili oil, lime juice, soy sauce, coriander"
    ),
    "Instructions": (
        "Cut the chickpea tofu into small pieces. "
        "Mix with shredded cabbage, garlic, peanuts and sesame seeds. "
        "Season with chili oil, lime juice and soy sauce. "
        "Garnish with coriander."
    ),
    "Image_Name": "shan-tofu-salad",
    "Cleaned_Ingredients": (
        "chickpea tofu cabbage garlic peanut sesame chili oil "
        "lime soy sauce coriander"
    )
},

{
    "Title": "Pennywort Salad",
    "Ingredients": (
        "pennywort leaves, tomato, onion, peanuts, sesame seeds, "
        "garlic, lime juice, fish sauce, oil"
    ),
    "Instructions": (
        "Wash and cut the pennywort leaves. "
        "Mix with sliced tomato and onion. "
        "Add peanuts, sesame seeds and garlic. "
        "Season with lime juice, fish sauce and oil."
    ),
    "Image_Name": "pennywort-salad",
    "Cleaned_Ingredients": (
        "pennywort tomato onion peanut sesame garlic lime fish sauce oil"
    )
},

{
    "Title": "Burmese Cucumber Salad",
    "Ingredients": (
        "cucumber, onion, peanuts, sesame seeds, chili, "
        "lime juice, fish sauce, garlic"
    ),
    "Instructions": (
        "Slice the cucumber and onion thinly. "
        "Mix with crushed peanuts, sesame seeds and garlic. "
        "Season with chili, lime juice and fish sauce."
    ),
    "Image_Name": "burmese-cucumber-salad",
    "Cleaned_Ingredients": (
        "cucumber onion peanut sesame chili lime fish sauce garlic"
    )
},

{
    "Title": "Burmese Potato Salad",
    "Ingredients": (
        "potato, onion, tomato, peanuts, sesame seeds, "
        "lime juice, fish sauce, chili, coriander"
    ),
    "Instructions": (
        "Boil the potatoes until tender and cut into pieces. "
        "Mix with onion, tomato, peanuts and sesame seeds. "
        "Season with lime juice, fish sauce and chili. "
        "Garnish with coriander."
    ),
    "Image_Name": "burmese-potato-salad",
    "Cleaned_Ingredients": (
        "potato onion tomato peanut sesame lime fish sauce chili coriander"
    )
},

{
    "Title": "Burmese Chickpea Salad",
    "Ingredients": (
        "chickpeas, onion, tomato, cabbage, garlic, chili, "
        "lime juice, fish sauce, coriander"
    ),
    "Instructions": (
        "Cook the chickpeas until tender and allow them to cool. "
        "Mix with onion, tomato, cabbage and garlic. "
        "Season with chili, lime juice and fish sauce. "
        "Garnish with coriander."
    ),
    "Image_Name": "burmese-chickpea-salad",
    "Cleaned_Ingredients": (
        "chickpea onion tomato cabbage garlic chili lime fish sauce coriander"
    )
},

{
    "Title": "Burmese Roselle Leaves Curry",
    "Ingredients": (
        "roselle leaves, bamboo shoots, garlic, onion, chili, "
        "fish paste, turmeric, oil"
    ),
    "Instructions": (
        "Wash the roselle leaves and prepare the bamboo shoots. "
        "Cook onion and garlic in oil with turmeric. "
        "Add the roselle leaves, bamboo shoots, chili and fish paste. "
        "Cook until the leaves become tender."
    ),
    "Image_Name": "roselle-leaves-curry",
    "Cleaned_Ingredients": (
        "roselle leaves bamboo shoots garlic onion chili "
        "fish paste turmeric oil"
    )
},

{
    "Title": "Burmese Bamboo Shoot Curry",
    "Ingredients": (
        "bamboo shoots, pork, onion, garlic, ginger, turmeric, "
        "chili, fish sauce, oil"
    ),
    "Instructions": (
        "Prepare the bamboo shoots and cut the pork into pieces. "
        "Cook onion, garlic and ginger in oil with turmeric. "
        "Add pork and cook until partly tender. "
        "Add bamboo shoots, chili and fish sauce and simmer until cooked."
    ),
    "Image_Name": "burmese-bamboo-shoot-curry",
    "Cleaned_Ingredients": (
        "bamboo shoots pork onion garlic ginger turmeric "
        "chili fish sauce oil"
    )
},

{
    "Title": "Burmese Beef Curry",
    "Ingredients": (
        "beef, onion, garlic, ginger, tomato, turmeric, "
        "chili powder, fish sauce, oil"
    ),
    "Instructions": (
        "Cook onion, garlic and ginger in oil until fragrant. "
        "Add turmeric, chili powder and tomato. "
        "Add the beef and fish sauce. "
        "Cook slowly until the beef becomes tender."
    ),
    "Image_Name": "burmese-beef-curry",
    "Cleaned_Ingredients": (
        "beef onion garlic ginger tomato turmeric chili fish sauce oil"
    )
},

{
    "Title": "Burmese Prawn Curry",
    "Ingredients": (
        "prawns, onion, garlic, tomato, turmeric, chili, "
        "fish sauce, oil"
    ),
    "Instructions": (
        "Cook onion and garlic in oil with turmeric. "
        "Add tomato and chili and cook until soft. "
        "Add prawns and fish sauce and cook until the prawns are done."
    ),
    "Image_Name": "burmese-prawn-curry",
    "Cleaned_Ingredients": (
        "prawn onion garlic tomato turmeric chili fish sauce oil"
    )
},

{
    "Title": "Burmese Lentil Soup",
    "Ingredients": (
        "yellow lentils, onion, garlic, turmeric, tomato, "
        "cumin, chili, oil, coriander"
    ),
    "Instructions": (
        "Boil the lentils until soft. "
        "Cook onion and garlic with turmeric, cumin and tomato. "
        "Add the cooked lentils and simmer together. "
        "Garnish with coriander."
    ),
    "Image_Name": "burmese-lentil-soup",
    "Cleaned_Ingredients": (
        "yellow lentils onion garlic turmeric tomato cumin chili oil coriander"
    )
},



{
    "Title": "Kauk Nyin Paung",
    "Ingredients": (
        "sticky rice, sesame seeds, coconut, salt"
    ),
    "Instructions": (
        "Soak the sticky rice and steam until soft. "
        "Serve the warm sticky rice with sesame seeds, "
        "grated coconut and a small amount of salt."
    ),
    "Image_Name": "kauk-nyin-paung",
    "Cleaned_Ingredients": (
        "sticky rice sesame coconut salt"
    )
},


{
    "Title": "Baya Kyaw",
    "Ingredients": (
        "yellow split peas, onion, garlic, chili, coriander, "
        "turmeric, salt, oil"
    ),
    "Instructions": (
        "Soak the split peas and grind them into a coarse mixture. "
        "Mix with onion, garlic, chili, coriander and turmeric. "
        "Shape into small fritters and fry until golden."
    ),
    "Image_Name": "baya-kyaw",
    "Cleaned_Ingredients": (
        "yellow split peas onion garlic chili coriander turmeric salt oil"
    )
},




{
    "Title": "Burmese Cauliflower Curry",
    "Ingredients": (
        "cauliflower, onion, garlic, ginger, tomato, turmeric, "
        "chili, oil, fish sauce"
    ),
    "Instructions": (
        "Cook onion, garlic and ginger in oil with turmeric. "
        "Add tomato and chili. "
        "Add cauliflower and fish sauce and cook until tender."
    ),
    "Image_Name": "burmese-cauliflower-curry",
    "Cleaned_Ingredients": (
        "cauliflower onion garlic ginger tomato turmeric chili oil fish sauce"
    )
},

{
    "Title": "Burmese Eggplant Curry",
    "Ingredients": (
        "eggplant, onion, garlic, tomato, turmeric, chili, "
        "fish sauce, oil"
    ),
    "Instructions": (
        "Cook onion and garlic in oil with turmeric. "
        "Add tomato and chili. "
        "Add eggplant and fish sauce and simmer until the eggplant is soft."
    ),
    "Image_Name": "burmese-eggplant-curry",
    "Cleaned_Ingredients": (
        "eggplant onion garlic tomato turmeric chili fish sauce oil"
    )
},

{
    "Title": "Burmese Long Bean Salad",
    "Ingredients": (
        "long beans, tomato, onion, peanuts, sesame seeds, garlic, "
        "lime juice, fish sauce"
    ),
    "Instructions": (
        "Blanch the long beans and cut them into small pieces. "
        "Mix with tomato, onion, peanuts, sesame seeds and garlic. "
        "Season with lime juice and fish sauce."
    ),
    "Image_Name": "burmese-long-bean-salad",
    "Cleaned_Ingredients": (
        "long beans tomato onion peanut sesame garlic lime fish sauce"
    )
},


{
    "Title": "Burmese Corn Salad",
    "Ingredients": (
        "corn, tomato, onion, peanuts, chili, lime juice, "
        "fish sauce, coriander"
    ),
    "Instructions": (
        "Cook the corn and allow it to cool. "
        "Mix with tomato, onion and peanuts. "
        "Season with chili, lime juice and fish sauce. "
        "Garnish with coriander."
    ),
    "Image_Name": "burmese-corn-salad",
    "Cleaned_Ingredients": (
        "corn tomato onion peanut chili lime fish sauce coriander"
    )
}



]


df = pd.read_csv(DATASET_PATH)

print("Before:", len(df))


new_df = pd.DataFrame(myanmar_recipes)


# Prevent duplicates if script is run more than once
existing_titles = set(
    df["Title"]
    .astype(str)
    .str.strip()
    .str.lower()
)


new_df = new_df[
    ~new_df["Title"]
    .str.strip()
    .str.lower()
    .isin(existing_titles)
]


if new_df.empty:
    print("No new Myanmar recipes added.")
    print("They may already exist.")
else:
    df = pd.concat(
        [df, new_df],
        ignore_index=True
    )

    df.to_csv(
        DATASET_PATH,
        index=False
    )

    print("Added:", len(new_df))
    print("After:", len(df))

    print("\nAdded recipes:")

    for title in new_df["Title"]:
        print("-", title)