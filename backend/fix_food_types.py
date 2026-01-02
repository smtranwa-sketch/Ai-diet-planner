"""
Script to properly categorize foods as veg, non_veg, or vegan based on ingredients.
"""
import os
from pymongo import MongoClient

# MongoDB connection
MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongodb:27017/diet_planner")
client = MongoClient(MONGO_URI)
db = client.get_database()
foods_collection = db["foods"]

# Non-vegetarian keywords (eggs, meat, seafood)
NON_VEG_KEYWORDS = [
    "chicken", "mutton", "lamb", "beef", "pork", "fish", "prawn", "shrimp",
    "crab", "egg", "keema", "tikka chicken", "tandoori chicken", "butter chicken",
    "biryani chicken", "biryani mutton", "biryani fish", "biryani prawn",
    "meat", "seafood"
]

# Vegan-specific keywords (no dairy, no eggs, no animal products)
VEGAN_EXCLUDE = [
    "paneer", "cheese", "butter", "ghee", "curd", "yogurt", "yoghurt",
    "cream", "milk", "dahi", "lassi", "raita", "egg"
]

def is_non_veg(food_name: str) -> bool:
    """Check if food contains non-veg ingredients."""
    food_lower = food_name.lower()
    return any(keyword in food_lower for keyword in NON_VEG_KEYWORDS)

def is_vegan(food_name: str) -> bool:
    """Check if food is vegan (no animal products at all)."""
    food_lower = food_name.lower()
    # If it's non-veg, it's not vegan
    if is_non_veg(food_name):
        return False
    # If it contains dairy/eggs, it's not vegan
    if any(keyword in food_lower for keyword in VEGAN_EXCLUDE):
        return False
    return True

def categorize_foods():
    """Categorize all foods in the database."""
    
    print("🔄 Starting food categorization...")
    
    # Get all foods
    all_foods = list(foods_collection.find({}))
    print(f"📊 Total foods: {len(all_foods)}")
    
    veg_count = 0
    non_veg_count = 0
    vegan_count = 0
    
    for food in all_foods:
        food_name = food.get("food", "")
        current_type = food.get("type", "balanced")
        
        # Determine the correct type
        if is_non_veg(food_name):
            new_type = "non_veg"
            non_veg_count += 1
        elif is_vegan(food_name):
            new_type = "vegan"
            vegan_count += 1
        else:
            new_type = "veg"
            veg_count += 1
        
        # Update if type has changed
        if current_type != new_type:
            foods_collection.update_one(
                {"_id": food["_id"]},
                {"$set": {"type": new_type}}
            )
    
    print(f"\n✅ Categorization complete!")
    print(f"🥗 Vegetarian: {veg_count} foods")
    print(f"🍗 Non-Vegetarian: {non_veg_count} foods")
    print(f"🌱 Vegan: {vegan_count} foods")
    
    # Show some examples
    print("\n📋 Sample Non-Veg Foods:")
    non_veg_samples = foods_collection.find({"type": "non_veg"}).limit(5)
    for i, food in enumerate(non_veg_samples, 1):
        print(f"   {i}. {food['food']}")
    
    print("\n📋 Sample Veg Foods:")
    veg_samples = foods_collection.find({"type": "veg"}).limit(5)
    for i, food in enumerate(veg_samples, 1):
        print(f"   {i}. {food['food']}")
    
    print("\n📋 Sample Vegan Foods:")
    vegan_samples = foods_collection.find({"type": "vegan"}).limit(5)
    for i, food in enumerate(vegan_samples, 1):
        print(f"   {i}. {food['food']}")

if __name__ == "__main__":
    categorize_foods()
    print("\n🎉 Done! Foods are now properly categorized.")
