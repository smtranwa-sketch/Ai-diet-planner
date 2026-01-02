"""
Seed database with 900+ Indian-focused foods - comprehensive variety
"""
import os
import json
from datetime import datetime, timezone
from dotenv import load_dotenv
from pymongo import MongoClient

def seed_comprehensive_foods():
    """Seed with generated comprehensive food database"""
    load_dotenv()
    mongo_uri = os.getenv("MONGO_URI")
    if not mongo_uri:
        raise RuntimeError("MONGO_URI not set")

    # Load generated foods
    with open("generated_foods.json", "r") as f:
        foods = json.load(f)
    
    # Add timestamps
    for food in foods:
        food["createdAt"] = datetime.now(tz=timezone.utc)
    
    client = MongoClient(mongo_uri)
    try:
        db = client["diet_planner"]
        foods_collection = db["foods"]
        print("✅ Connected to MongoDB")

        # Clear existing
        existing = foods_collection.count_documents({})
        if existing > 0:
            print(f"⚠️  Deleting {existing} existing foods...")
            foods_collection.delete_many({})
        
        # Insert new comprehensive database
        result = foods_collection.insert_many(foods)
        print(f"✅ Inserted {len(result.inserted_ids)} food items!")
        
        # Verify distribution
        breakfast = foods_collection.count_documents({"mealType": "breakfast"})
        lunch = foods_collection.count_documents({"mealType": "lunch"})
        dinner = foods_collection.count_documents({"mealType": "dinner"})
        snacks = foods_collection.count_documents({"mealType": "snacks"})
        
        print(f"\n📊 Food Distribution:")
        print(f"   🌅 Breakfast: {breakfast} items")
        print(f"   🍛 Lunch: {lunch} items")
        print(f"   🍽️  Dinner: {dinner} items")
        print(f"   🍿 Snacks: {snacks} items")
        print(f"\n🎉 Total Variety: {len(foods)} unique dishes!")
        
        # Show sample variety
        print(f"\n🔍 Sample Dishes:")
        samples = list(foods_collection.find().limit(10))
        for idx, food in enumerate(samples, 1):
            print(f"   {idx}. {food['food']} - {food['calories']} cal")
            
    except Exception as exc:
        print(f"❌ Error: {exc}")
        raise
    finally:
        client.close()

if __name__ == "__main__":
    seed_comprehensive_foods()
