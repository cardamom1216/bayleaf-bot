import json
import difflib
import config
from pathlib import Path

##top runner for getting all the recipes formatted within python

recipe_path = config.RECIPE_DIR
recipes = {}

for file in recipe_path.iterdir():
    if file.is_file():
        recipe = json.loads(file.read_text())
        if "crafting" not in recipe["type"]:
            continue
        if "result" not in recipe:
            continue
        else:
            try:
                name = recipe["result"]["id"].removeprefix("minecraft:")
            except KeyError:
                print("weirdo: ", file.name, recipe["result"])
            recipes.setdefault(name, []).append(recipe)


## sample input set
# "minecraft:acacia_stairs", "acacia_stairs" "acacia stairs"
# "acasia stair" "acacia stairs "Acacia Stairs"

def get_recipe_json(name):
    
    if not name or not name.strip():
        return None, None, False
    
    formatted = name.strip().lower().removeprefix("minecraft:")
    formatted = "_".join(formatted.split())
        
    #final output should be item_name
    autocorrected = False
    item_names = list(recipes.keys()) 
       
    if(recipes.get(formatted) is not None):
        return recipes[formatted], formatted, autocorrected
    else:
        match = difflib.get_close_matches(formatted, recipes.keys(), n=1, cutoff = 0.6)
        if not match:
            return None, None, autocorrected
        else:
            autocorrected = True
            return recipes[match[0]], match[0], autocorrected    



if __name__ == "__main__":
    print(len(recipes), "recipes loaded")
    