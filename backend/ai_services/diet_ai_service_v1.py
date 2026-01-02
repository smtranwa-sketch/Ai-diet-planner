"""
Diet AI Service V1 - Original implementation
Uses rule-based logic with Gemini AI fallback
"""

import logging
import random
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict

import requests
from motor.motor_asyncio import AsyncIOMotorCollection

from models.user_model import UserInDB
from models.food_model import MealType
from utils.settings import get_settings
from .base_ai_service import BaseAIService

_LOGGER = logging.getLogger(__name__)


class DietAIServiceV1(BaseAIService):
    """
    Version 1: Rule-based AI with external API enhancement
    - Simple calorie calculations
    - Random meal selection within macro targets
    - Gemini API for natural language responses
    """
    
    ACTIVITY_FACTORS = {
        "sedentary": 1.2,
        "light": 1.375,
        "moderate": 1.55,
        "active": 1.725,
        "very_active": 1.9,
    }
    
    MEAL_DISTRIBUTION = {
        "breakfast": 0.25,
        "lunch": 0.35,
        "dinner": 0.30,
        "snacks": 0.10,
    }
    
    def __init__(self):
        super().__init__(version="v1")
        self.settings = get_settings()
    
    async def generate_diet_plan(
        self,
        user: UserInDB,
        foods_collection: AsyncIOMotorCollection,
        preferences: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Generate weekly diet plan using V1 logic."""
        
        # Calculate daily calorie target
        bmr = self._calculate_bmr(user)
        tdee = bmr * self.ACTIVITY_FACTORS.get(user.activity_level, 1.55)
        
        # Adjust for goal
        if user.goal == "weight_loss":
            daily_calories = tdee - 500
        elif user.goal == "muscle_gain":
            daily_calories = tdee + 300
        else:
            daily_calories = tdee
        
        # Generate 7-day plan
        weekly_plan = []
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        
        for day in days:
            daily_meals = await self._generate_daily_meals(
                daily_calories,
                foods_collection,
                user.dietary_restrictions or []
            )
            weekly_plan.append({
                "day": day,
                "meals": daily_meals,
                "total_calories": sum(m["calories"] for m in daily_meals),
                "total_protein": sum(m["protein"] for m in daily_meals)
            })
        
        return {
            "plan": weekly_plan,
            "target_calories": daily_calories,
            "generated_by": self.version,
            "generated_at": datetime.utcnow().isoformat()
        }
    
    async def suggest_food_substitution(
        self,
        original_food: str,
        user_context: Dict[str, Any],
        foods_collection: AsyncIOMotorCollection,
        constraints: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Find similar foods based on calories and macros."""
        
        # Find the original food
        original = await foods_collection.find_one(
            {"food": {"$regex": original_food, "$options": "i"}}
        )
        
        if not original:
            return {"substitutions": [], "reason": "Original food not found"}
        
        # Find similar foods (±20% calories)
        calorie_range = original["calories"] * 0.2
        cursor = foods_collection.find({
            "calories": {
                "$gte": original["calories"] - calorie_range,
                "$lte": original["calories"] + calorie_range
            },
            "food": {"$ne": original["food"]}
        }).limit(5)
        
        alternatives = []
        async for food in cursor:
            alternatives.append({
                "name": food["food"],
                "calories": food["calories"],
                "protein": food.get("protein", 0),
                "similarity_score": self._calculate_similarity(original, food)
            })
        
        # Sort by similarity
        alternatives.sort(key=lambda x: x["similarity_score"], reverse=True)
        
        return {
            "original": original["food"],
            "substitutions": alternatives[:3],
            "reason": f"Found {len(alternatives)} alternatives with similar macros",
            "version": self.version
        }
    
    async def analyze_progress(
        self,
        user: UserInDB,
        consumption_history: List[Dict[str, Any]],
        days: int = 7
    ) -> Dict[str, Any]:
        """Analyze adherence to calorie and macro goals."""
        
        if not consumption_history:
            return {
                "message": "No consumption data available",
                "adherence_score": 0
            }
        
        # Calculate target
        bmr = self._calculate_bmr(user)
        tdee = bmr * self.ACTIVITY_FACTORS.get(user.activity_level, 1.55)
        target_calories = tdee
        
        if user.goal == "weight_loss":
            target_calories -= 500
        elif user.goal == "muscle_gain":
            target_calories += 300
        
        # Analyze actual consumption
        daily_totals = defaultdict(lambda: {"calories": 0, "protein": 0})
        
        for entry in consumption_history[-days:]:
            day = entry.get("date", "unknown")
            daily_totals[day]["calories"] += entry.get("calories", 0)
            daily_totals[day]["protein"] += entry.get("protein", 0)
        
        # Calculate adherence
        total_days = len(daily_totals)
        days_on_target = sum(
            1 for day_data in daily_totals.values()
            if abs(day_data["calories"] - target_calories) <= target_calories * 0.1
        )
        
        adherence_score = (days_on_target / total_days * 100) if total_days > 0 else 0
        
        avg_calories = sum(d["calories"] for d in daily_totals.values()) / total_days if total_days > 0 else 0
        
        return {
            "adherence_score": round(adherence_score, 2),
            "days_analyzed": total_days,
            "target_calories": target_calories,
            "average_calories": round(avg_calories, 2),
            "recommendation": self._get_recommendation(adherence_score, avg_calories, target_calories),
            "version": self.version
        }
    
    async def chat_response(
        self,
        message: str,
        user_context: Dict[str, Any],
        foods_collection: AsyncIOMotorCollection,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """Generate chatbot response using Gemini or fallback logic."""
        
        # Try Gemini first
        gemini_response = await self._call_gemini(message, user_context)
        if gemini_response:
            return {
                "reply": gemini_response,
                "source": "gemini",
                "version": self.version
            }
        
        # Fallback to simple pattern matching
        message_lower = message.lower()
        
        if "calorie" in message_lower and "in" in message_lower:
            food_name = message_lower.split("in", 1)[-1].strip(" ?!.")
            food = await foods_collection.find_one(
                {"food": {"$regex": food_name, "$options": "i"}}
            )
            if food:
                reply = f"{food['food']} has approximately {food['calories']} calories per serving."
            else:
                reply = f"I couldn't find nutritional information for '{food_name}'."
        
        elif "high protein" in message_lower:
            cursor = foods_collection.find().sort("protein", -1).limit(5)
            foods = [f async for f in cursor]
            reply = "High protein foods:\n" + "\n".join(
                f"• {f['food']}: {f.get('protein', 0)}g protein"
                for f in foods
            )
        
        else:
            reply = "I can help you with calorie information, high-protein foods, and diet recommendations. What would you like to know?"
        
        return {
            "reply": reply,
            "source": "fallback",
            "version": self.version
        }
    
    # Helper methods
    
    def _calculate_bmr(self, user: UserInDB) -> float:
        """Calculate Basal Metabolic Rate using Mifflin-St Jeor equation."""
        if user.gender == "male":
            return (10 * user.weight) + (6.25 * user.height) - (5 * user.age) + 5
        else:
            return (10 * user.weight) + (6.25 * user.height) - (5 * user.age) - 161
    
    async def _generate_daily_meals(
        self,
        daily_calories: float,
        foods_collection: AsyncIOMotorCollection,
        restrictions: List[str]
    ) -> List[Dict[str, Any]]:
        """Generate meals for one day."""
        
        meals = []
        meal_types = ["breakfast", "lunch", "dinner", "snacks"]
        
        for meal_type in meal_types:
            target_calories = daily_calories * self.MEAL_DISTRIBUTION[meal_type]
            
            # Simple random selection (V1 logic)
            cursor = foods_collection.aggregate([
                {"$match": {"calories": {"$lte": target_calories * 1.2}}},
                {"$sample": {"size": 3}}
            ])
            
            meal_foods = [f async for f in cursor]
            
            if meal_foods:
                selected = random.choice(meal_foods)
                meals.append({
                    "meal_type": meal_type,
                    "food": selected["food"],
                    "calories": selected["calories"],
                    "protein": selected.get("protein", 0),
                    "carbs": selected.get("carbs", 0),
                    "fat": selected.get("fat", 0)
                })
        
        return meals
    
    def _calculate_similarity(self, food1: Dict, food2: Dict) -> float:
        """Simple similarity score based on macros."""
        cal_diff = abs(food1["calories"] - food2["calories"])
        protein_diff = abs(food1.get("protein", 0) - food2.get("protein", 0))
        
        # Lower difference = higher similarity
        score = 100 - (cal_diff / 10 + protein_diff)
        return max(0, score)
    
    def _get_recommendation(self, adherence: float, avg: float, target: float) -> str:
        """Generate recommendation based on adherence."""
        if adherence >= 80:
            return "Excellent! You're staying on track with your diet goals."
        elif adherence >= 60:
            return "Good progress! Try to be more consistent with your meal planning."
        else:
            diff = avg - target
            if diff > 0:
                return f"You're consuming {int(diff)} more calories than your target. Consider smaller portions or lower-calorie alternatives."
            else:
                return f"You're under your calorie target by {int(abs(diff))}. Make sure you're eating enough to support your goals."
    
    async def _call_gemini(self, message: str, context: Dict[str, Any]) -> Optional[str]:
        """Call Gemini API for enhanced responses."""
        api_key = self.settings.gemini_api_key
        if not api_key:
            return None
        
        try:
            url = f"https://generativelanguage.googleapis.com/v1/models/gemini-pro:generateContent?key={api_key}"
            
            prompt = f"""You are a helpful diet and nutrition assistant.
User context: {context}
User message: {message}

Provide a helpful, concise response about diet and nutrition."""
            
            response = requests.post(
                url,
                json={"contents": [{"parts": [{"text": prompt}]}]},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            _LOGGER.warning(f"Gemini API call failed: {e}")
        
        return None
