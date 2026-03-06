import pandas as pd
import re
from typing import List, Tuple, Dict, Any

# -------- CONFIG --------
DATASET_FILE = "Indain_Food_Cuisine_Dataset.csv"


# -------- INGREDIENT CLEANING --------
def clean_ingredient_list(ingredient_str: str) -> List[str]:

    if pd.isna(ingredient_str):
        return []

    cleaned_str = ingredient_str.replace("\n", ",").lower()
    cleaned_str = re.sub(r"\(.*?\)", "", cleaned_str)

    ingredients = []

    for item in re.split(r",|;", cleaned_str):

        item = re.sub(
            r"\b\d+\s*(cup|cups|tsp|tbsp|teaspoon|tablespoon|g|kg|ml|lb|oz|pinch|sprig|clove)s?\b",
            "",
            item,
        )

        item = item.replace("to taste", "")
        item = re.sub(r"[^a-z\s]", "", item)
        item = item.strip()

        if len(item) > 2:
            ingredients.append(item)

    return list(set(ingredients))


# -------- FIND BEST MATCH --------
def find_best_recipe_match(
    user_ingredients: List[str], df: pd.DataFrame
) -> Tuple[Dict[str, Any], int]:

    best_match_count = -1
    best_match_recipe = None

    user_set = set(user_ingredients)

    for index, row in df.iterrows():

        recipe_set = set(row["ingredients_list"])

        match_count = len(user_set.intersection(recipe_set))

        if match_count > best_match_count:
            best_match_count = match_count
            best_match_recipe = row

    return best_match_recipe, best_match_count


# -------- MAIN PROGRAM --------
def main_cli():

    print("\n----- Recipe Recommendation System -----")

    try:
        df = pd.read_csv(DATASET_FILE, encoding="utf-8")

    except FileNotFoundError:
        print("Dataset file not found.")
        return

    except Exception as e:
        print("Error reading dataset:", e)
        return

    # Remove rows with missing ingredients
    df = df.dropna(subset=["Ingredients_of_Dish"])

    # Create cleaned ingredient list
    df["ingredients_list"] = df["Ingredients_of_Dish"].apply(clean_ingredient_list)

    print(f"\nLoaded {len(df)} recipes successfully.")

    # -------- USER LOOP --------
    while True:

        user_input = input(
            "\nEnter ingredients (comma separated) OR type 'exit' to quit:\n> "
        )

        if user_input.lower() == "exit":
            break

        user_ingredients = clean_ingredient_list(user_input)

        if not user_ingredients:
            print("Please enter valid ingredients.")
            continue

        best_recipe, match_count = find_best_recipe_match(user_ingredients, df)

        print("\n" + "=" * 60)

        if best_recipe is not None and match_count > 0:

            print(f"BEST MATCH FOUND (Score: {match_count})")
            print("=" * 60)

            print(f"\nRecipe Name : {best_recipe['name_of_Dish']}")
            print(f"Cuisine     : {best_recipe['Cuisine_name']}")
            print(f"Course      : {best_recipe['Course_name']}")

            print("\nPreparation Time :", best_recipe["Prepration_time"])
            print("Cooking Time     :", best_recipe["Cooking_time"])
            print("Total Time       :", best_recipe["Total_time"])

            print("\nInstructions:\n")

            instructions = str(best_recipe["Recipe_Instructions"]).strip()
            instructions = re.sub(r"\d+\.\s*", "- ", instructions)

            print(instructions)

        else:
            print("No matching recipe found.")

        print("=" * 60)

    print("\nGoodbye!")


# -------- RUN --------
if __name__ == "__main__":
    main_cli()