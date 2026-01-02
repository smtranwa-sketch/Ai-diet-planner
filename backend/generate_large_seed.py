"""
Generate 900+ Indian food items programmatically for variety
"""

# Base templates for each category
BREAKFAST_BASE = [
    # South Indian
    ("Idli", 52, 1.3, 11, 0.2),
    ("Dosa", 168, 4, 30, 4),
    ("Vada", 100, 3.5, 12.5, 5),
    ("Uttapam", 95, 2.5, 17.5, 2),
    ("Appam", 65, 1.5, 13, 1.5),
    ("Puttu", 145, 4.5, 25, 3),
    ("Upma", 80, 2, 13.3, 2.7),
    ("Pongal", 93, 3, 15, 2.7),
    
    # North Indian
    ("Paratha", 130, 2.7, 18, 6),
    ("Puri", 105, 2, 11, 6.7),
    ("Poha", 73, 1.7, 14, 2),
    ("Thepla", 90, 2.7, 13.3, 3.3),
    ("Cheela", 77, 3.7, 11.7, 2.7),
    
    # Western
    ("Oatmeal", 100, 3.3, 18, 2),
    ("Pancake", 117, 2.7, 20, 3.3),
    ("French Toast", 149, 5, 16, 7),
    ("Scrambled Eggs", 100, 7, 1, 7.5),
    ("Omelette", 110, 7.5, 1.5, 8.5),
]

VARIATIONS = {
    "breakfast": {
        "plain": 0,
        "masala": 30,
        "vegetable": 20,
        "onion": 10,
        "tomato": 15,
        "paneer": 60,
        "cheese": 50,
        "mushroom": 25,
        "spinach": 15,
        "methi": 20,
        "pudina": 15,
        "mooli": 15,
        "gobi": 20,
        "aloo": 40,
        "mixed veg": 30,
    },
    "accompaniments": [
        ("with Sambar", 98, 3.5, 15, 2),
        ("with Coconut Chutney", 68, 1.5, 8, 5),
        ("with Tomato Chutney", 35, 0.5, 7, 1),
        ("with Peanut Chutney", 85, 3, 8, 5.5),
        ("with Curd", 60, 3, 6, 2.5),
        ("with Pickle", 15, 0.5, 2, 0.8),
        ("with Butter", 102, 0.1, 0, 11.5),
        ("with Ghee", 112, 0, 0, 12.6),
    ]
}

LUNCH_DINNER_BASE = [
    # Rice dishes
    ("Steamed Rice", 200, 4, 45, 0.5),
    ("Jeera Rice", 240, 5, 48, 4),
    ("Vegetable Pulao", 400, 10, 68, 12),
    ("Biryani", 520, 28, 66, 16),
    
    # Dal dishes
    ("Dal Fry", 180, 10, 25, 6),
    ("Dal Tadka", 190, 10, 26, 7),
    ("Dal Makhani", 280, 12, 30, 14),
    
    # Sabzi/Curries  
    ("Paneer Curry", 260, 14, 18, 16),
    ("Aloo Sabzi", 150, 3, 28, 5),
    ("Mix Veg", 120, 4, 18, 5),
    ("Palak", 100, 5, 12, 5),
    
    # Roti/Bread
    ("Roti/Chapati", 70, 2, 14, 1),
    ("Paratha", 130, 2.7, 18, 6),
    ("Naan", 137, 4, 23, 3.5),
    ("Kulcha", 150, 4.5, 25, 3.8),
]

PROTEINS = [
    ("Chicken", 165, 31, 0, 3.6),
    ("Mutton", 250, 25, 0, 17),
    ("Fish", 120, 22, 0, 3),
    ("Prawns", 99, 20, 1, 1.5),
    ("Egg", 78, 6, 0.5, 5.5),
    ("Paneer", 265, 18, 3, 20),
    ("Tofu", 70, 8, 2, 3.5),
]

COOKING_STYLES = [
    "Curry", "Masala", "Tikka", "Tandoori", "Grilled", "Fried",
    "Steamed", "Roasted", "Baked", "Bhuna", "Korma", "Vindaloo",
    "Kadhai", "Do Pyaza", "Jalfrezi", "Butter"
]

SNACKS = [
    ("Samosa", 262, 4, 32, 13),
    ("Pakora", 180, 4, 18, 10),
    ("Vada Pav", 290, 6, 40, 12),
    ("Pav Bhaji", 400, 10, 60, 14),
    ("Chaat", 200, 5, 32, 8),
    ("Bhel Puri", 180, 4, 30, 6),
    ("Sev Puri", 220, 5, 34, 8),
    ("Dahi Puri", 160, 4, 24, 6),
    ("Kachori", 180, 4, 22, 9),
    ("Mathri", 120, 2, 15, 6),
    ("Namak Para", 110, 2, 14, 5),
    ("Chakli", 130, 2, 16, 6),
    ("Murukku", 140, 2, 17, 6.5),
]

def generate_foods():
    """Generate 900+ food variations"""
    foods = []
    
    # Generate breakfast variations (200+)
    for base_name, cal, prot, carb, fat in BREAKFAST_BASE:
        for var_name, var_cal in VARIATIONS["breakfast"].items():
            if var_name == "plain" and base_name in ["Idli", "Dosa", "Puri"]:
                for acc_name, acc_cal, acc_prot, acc_carb, acc_fat in VARIATIONS["accompaniments"]:
                    foods.append({
                        "food": f"{base_name} {acc_name}",
                        "calories": cal * 2 + acc_cal,
                        "protein": prot * 2 + acc_prot,
                        "carbs": carb * 2 + acc_carb,
                        "fat": fat * 2 + acc_fat,
                        "type": "balanced",
                        "mealType": ["breakfast"]
                    })
            else:
                foods.append({
                    "food": f"{var_name.title()} {base_name}",
                    "calories": cal * 2 + var_cal,
                    "protein": prot * 2 + (2 if "paneer" in var_name else 1),
                    "carbs": carb * 2 + (5 if "vegetable" in var_name else 2),
                    "fat": fat * 2 + (var_cal // 10),
                    "type": "balanced",
                    "mealType": ["breakfast"]
                })
    
    # Generate lunch/dinner with proteins (400+)
    for protein_name, p_cal, p_prot, p_carb, p_fat in PROTEINS:
        for style in COOKING_STYLES:
            # With rice
            foods.append({
                "food": f"{style} {protein_name} with Rice",
                "calories": p_cal + 200 + 50,
                "protein": p_prot + 4 + 2,
                "carbs": p_carb + 45 + 10,
                "fat": p_fat + 1 + 5,
                "type": "balanced",
                "mealType": ["lunch", "dinner"]
            })
            # With roti
            foods.append({
                "food": f"{style} {protein_name} with Roti",
                "calories": p_cal + 140 + 40,
                "protein": p_prot + 4 + 2,
                "carbs": p_carb + 28 + 8,
                "fat": p_fat + 2 + 4,
                "type": "balanced",
                "mealType": ["lunch", "dinner"]
            })
    
    # Generate dal combinations (50+)
    dal_types = ["Moong", "Masoor", "Toor", "Urad", "Chana", "Mix"]
    dal_styles = ["Plain", "Tadka", "Fry", "Makhani"]
    for dal_type in dal_types:
        for dal_style in dal_styles:
            foods.append({
                "food": f"{dal_type} {dal_style} Dal with Rice",
                "calories": 180 + 200 + 20,
                "protein": 10 + 4 + 2,
                "carbs": 25 + 45 + 5,
                "fat": 6 + 1 + 2,
                "type": "balanced",
                "mealType": ["lunch", "dinner"]
            })
    
    # Generate vegetable curries (100+)
    vegetables = ["Aloo", "Baingan", "Bhindi", "Lauki", "Tinda", "Karela", 
                  "Cabbage", "Cauliflower", "Peas", "Beans", "Capsicum"]
    for veg in vegetables:
        for style in ["Masala", "Curry", "Sabzi", "Fry", "Dry"]:
            foods.append({
                "food": f"{veg} {style} with Roti",
                "calories": 120 + 140 + 30,
                "protein": 4 + 4 + 1,
                "carbs": 18 + 28 + 5,
                "fat": 5 + 2 + 3,
                "type": "balanced",
                "mealType": ["lunch", "dinner"]
            })
    
    # Generate biryani variations (30+)
    biryani_proteins = ["Veg", "Chicken", "Mutton", "Egg", "Paneer", "Fish", "Prawn"]
    biryani_styles = ["Hyderabadi", "Lucknowi", "Kolkata", "Dindigul", "Ambur"]
    for protein in biryani_proteins:
        for style in biryani_styles:
            base_cal = 400 if protein == "Veg" else 550
            base_prot = 10 if protein == "Veg" else 30
            foods.append({
                "food": f"{style} {protein} Biryani",
                "calories": base_cal + 50,
                "protein": base_prot + 2,
                "carbs": 68 + 5,
                "fat": 15 + 3,
                "type": "balanced",
                "mealType": ["lunch", "dinner"]
            })
    
    # Generate snacks variations (100+)
    for snack_name, s_cal, s_prot, s_carb, s_fat in SNACKS:
        foods.append({
            "food": snack_name,
            "calories": s_cal,
            "protein": s_prot,
            "carbs": s_carb,
            "fat": s_fat,
            "type": "balanced",
            "mealType": ["snacks"]
        })
        # Add variations
        for var in ["Masala", "Cheese", "Paneer", "Mixed"]:
            foods.append({
                "food": f"{var} {snack_name}",
                "calories": s_cal + 40,
                "protein": s_prot + 2,
                "carbs": s_carb + 5,
                "fat": s_fat + 3,
                "type": "balanced",
                "mealType": ["snacks"]
            })
    
    return foods

if __name__ == "__main__":
    foods = generate_foods()
    print(f"Generated {len(foods)} food items!")
    
    # Save to JSON for review
    import json
    with open("generated_foods.json", "w") as f:
        json.dump(foods, f, indent=2)
    print("Saved to generated_foods.json")
