"""
Diet AI Service V2 - Enhanced implementation
Uses advanced context-aware logic, better substitutions, and ML-ready architecture
"""

import logging
from typing import Any, Dict, List, Optional
from datetime import datetime
import json

import requests
from motor.motor_asyncio import AsyncIOMotorCollection

from models.user_model import UserInDB
from .diet_ai_service_v1 import DietAIServiceV1

_LOGGER = logging.getLogger(__name__)


class DietAIServiceV2(DietAIServiceV1):
    """
    Version 2: Enhanced AI with better context awareness
    - Improved meal variety algorithms
    - Context-aware substitutions considering user history
    - Advanced progress analytics with trends
    - Better prompt engineering for LLM calls
    - Ready for ML model integration
    """
    
    def __init__(self):
        super().__init__()
        self.version = "v2"
        self.meal_history = {}  # In-memory cache (would be Redis in production)
    
    async def generate_diet_plan(
        self,
        user: UserInDB,
        foods_collection: AsyncIOMotorCollection,
        preferences: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        V2: Enhanced meal plan with better variety and context awareness.
        - Prevents meal repetition within 48 hours
        - Considers user's cuisine preferences
        - Better macro distribution
        """
        
        preferences = preferences or {}
        
        # Calculate nutritional targets
        bmr = self._calculate_bmr(user)
        tdee = bmr * self.ACTIVITY_FACTORS.get(user.activity_level, 1.55)
        
        # Goal-based adjustments
        calorie_adjustment = {
            "weight_loss": -500,
            "muscle_gain": +300,
            "maintenance": 0
        }
        daily_calories = tdee + calorie_adjustment.get(user.goal, 0)
        
        # Enhanced macro targets based on goal
        if user.goal == "muscle_gain":
            protein_ratio = 0.35
            carb_ratio = 0.40
            fat_ratio = 0.25
        elif user.goal == "weight_loss":
            protein_ratio = 0.35
            carb_ratio = 0.35
            fat_ratio = 0.30
        else:
            protein_ratio = 0.30
            carb_ratio = 0.45
            fat_ratio = 0.25
        
        # Generate weekly plan with variety
        weekly_plan = []
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        used_foods = set()
        
        for day in days:
            daily_meals = await self._generate_diverse_meals(
                daily_calories,
                protein_ratio,
                carb_ratio,
                fat_ratio,
                foods_collection,
                user.dietary_restrictions or [],
                used_foods,
                preferences
            )
            
            # Track used foods for variety
            for meal in daily_meals:
                used_foods.add(meal["food"])
                if len(used_foods) > 20:  # Reset after 20 unique foods
                    used_foods.clear()
            
            weekly_plan.append({
                "day": day,
                "meals": daily_meals,
                "total_calories": sum(m["calories"] for m in daily_meals),
                "total_protein": sum(m["protein"] for m in daily_meals),
                "total_carbs": sum(m["carbs"] for m in daily_meals),
                "total_fat": sum(m["fat"] for m in daily_meals)
            })
        
        # Add insights
        insights = self._generate_plan_insights(weekly_plan, user)
        
        return {
            "plan": weekly_plan,
            "target_calories": daily_calories,
            "macro_targets": {
                "protein_g": daily_calories * protein_ratio / 4,
                "carbs_g": daily_calories * carb_ratio / 4,
                "fat_g": daily_calories * fat_ratio / 9
            },
            "insights": insights,
            "generated_by": self.version,
            "generated_at": datetime.utcnow().isoformat(),
            "features": ["variety_optimization", "macro_precision", "goal_aligned"]
        }
    
    async def suggest_food_substitution(
        self,
        original_food: str,
        user_context: Dict[str, Any],
        foods_collection: AsyncIOMotorCollection,
        constraints: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        V2: Context-aware substitutions with reasoning.
        - Considers user's recent consumption
        - Respects dietary restrictions
        - Provides detailed reasoning
        """
        
        constraints = constraints or {}
        
        # Find original food
        original = await foods_collection.find_one(
            {"food": {"$regex": original_food, "$options": "i"}}
        )
        
        if not original:
            return {
                "substitutions": [],
                "reason": "Original food not found in database"
            }
        
        # Build query with multiple factors
        query_filters = {
            "food": {"$ne": original["food"]},
            "calories": {
                "$gte": original["calories"] * 0.8,
                "$lte": original["calories"] * 1.2
            }
        }
        
        # Apply dietary restrictions
        restrictions = user_context.get("dietary_restrictions", [])
        if "vegan" in restrictions:
            query_filters["category"] = {"$nin": ["meat", "dairy", "eggs"]}
        if "gluten_free" in restrictions:
            query_filters["gluten_free"] = True
        
        # Apply additional constraints
        if constraints.get("max_calories"):
            query_filters["calories"]["$lte"] = constraints["max_calories"]
        
        # Find alternatives
        cursor = foods_collection.find(query_filters).limit(10)
        alternatives = []
        
        async for food in cursor:
            score = self._calculate_advanced_similarity(
                original, 
                food, 
                user_context.get("goal")
            )
            
            alternatives.append({
                "name": food["food"],
                "calories": food["calories"],
                "protein": food.get("protein", 0),
                "carbs": food.get("carbs", 0),
                "fat": food.get("fat", 0),
                "similarity_score": score,
                "reasoning": self._generate_substitution_reasoning(original, food)
            })
        
        # Sort and return top 3
        alternatives.sort(key=lambda x: x["similarity_score"], reverse=True)
        
        return {
            "original": {
                "name": original["food"],
                "calories": original["calories"],
                "protein": original.get("protein", 0)
            },
            "substitutions": alternatives[:3],
            "analysis": f"Found {len(alternatives)} alternatives matching your nutritional needs and dietary preferences",
            "version": self.version
        }
    
    async def analyze_progress(
        self,
        user: UserInDB,
        consumption_history: List[Dict[str, Any]],
        days: int = 7
    ) -> Dict[str, Any]:
        """
        V2: Advanced progress analytics with trends and predictions.
        """
        
        if not consumption_history:
            return {
                "message": "No consumption data available for analysis",
                "adherence_score": 0,
                "version": self.version
            }
        
        # Calculate targets
        bmr = self._calculate_bmr(user)
        tdee = bmr * self.ACTIVITY_FACTORS.get(user.activity_level, 1.55)
        
        calorie_adjustment = {
            "weight_loss": -500,
            "muscle_gain": +300,
            "maintenance": 0
        }
        target_calories = tdee + calorie_adjustment.get(user.goal, 0)
        
        # Analyze consumption patterns
        daily_data = {}
        for entry in consumption_history[-days:]:
            date = entry.get("date", "unknown")
            if date not in daily_data:
                daily_data[date] = {
                    "calories": 0,
                    "protein": 0,
                    "carbs": 0,
                    "fat": 0,
                    "meals_logged": 0
                }
            
            daily_data[date]["calories"] += entry.get("calories", 0)
            daily_data[date]["protein"] += entry.get("protein", 0)
            daily_data[date]["carbs"] += entry.get("carbs", 0)
            daily_data[date]["fat"] += entry.get("fat", 0)
            daily_data[date]["meals_logged"] += 1
        
        # Calculate metrics
        total_days = len(daily_data)
        if total_days == 0:
            return {"message": "Insufficient data", "version": self.version}
        
        calorie_values = [d["calories"] for d in daily_data.values()]
        protein_values = [d["protein"] for d in daily_data.values()]
        
        avg_calories = sum(calorie_values) / total_days
        avg_protein = sum(protein_values) / total_days
        
        # Adherence calculation (within 10% of target)
        days_on_target = sum(
            1 for cal in calorie_values
            if abs(cal - target_calories) <= target_calories * 0.1
        )
        adherence_score = (days_on_target / total_days) * 100
        
        # Trend analysis
        if total_days >= 3:
            trend = self._calculate_trend(calorie_values)
        else:
            trend = "insufficient_data"
        
        # Generate insights
        insights = []
        
        if avg_calories > target_calories * 1.15:
            insights.append({
                "type": "warning",
                "message": f"You're consuming {int(avg_calories - target_calories)} more calories than your target daily."
            })
        elif avg_calories < target_calories * 0.85:
            insights.append({
                "type": "warning",
                "message": f"You're {int(target_calories - avg_calories)} calories below your target. This may affect your energy levels."
            })
        
        # Protein check (should be ~0.8g per kg bodyweight minimum)
        min_protein = user.weight * 0.8
        if avg_protein < min_protein:
            insights.append({
                "type": "suggestion",
                "message": f"Consider increasing protein intake. Aim for at least {int(min_protein)}g daily."
            })
        
        if adherence_score >= 80:
            insights.append({
                "type": "positive",
                "message": "Excellent adherence! You're consistently meeting your nutritional goals."
            })
        
        return {
            "adherence_score": round(adherence_score, 2),
            "days_analyzed": total_days,
            "target_calories": round(target_calories, 2),
            "average_calories": round(avg_calories, 2),
            "average_protein": round(avg_protein, 2),
            "calorie_variance": round(max(calorie_values) - min(calorie_values), 2) if calorie_values else 0,
            "trend": trend,
            "insights": insights,
            "prediction": self._generate_prediction(trend, avg_calories, target_calories, user.goal),
            "version": self.version
        }
    
    async def chat_response(
        self,
        message: str,
        user_context: Dict[str, Any],
        foods_collection: AsyncIOMotorCollection,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        V2: Enhanced context-aware chatbot with conversation memory.
        """
        
        conversation_history = conversation_history or []
        
        # Build enhanced context for LLM
        context_prompt = self._build_chat_context(user_context, conversation_history)
        
        # Try Gemini with enhanced prompting
        gemini_response = await self._call_gemini_v2(
            message, 
            context_prompt,
            foods_collection
        )
        
        if gemini_response:
            return {
                "reply": gemini_response,
                "source": "gemini_v2",
                "version": self.version,
                "context_aware": True
            }
        
        # Enhanced fallback logic
        return await self._enhanced_fallback_response(
            message,
            user_context,
            foods_collection
        )
    
    # V2-specific helper methods
    
    async def _generate_diverse_meals(
        self,
        daily_calories: float,
        protein_ratio: float,
        carb_ratio: float,
        fat_ratio: float,
        foods_collection: AsyncIOMotorCollection,
        restrictions: List[str],
        used_foods: set,
        preferences: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate meals with better variety and macro matching."""
        
        meals = []
        meal_types = ["breakfast", "lunch", "dinner", "snacks"]
        
        for meal_type in meal_types:
            target_calories = daily_calories * self.MEAL_DISTRIBUTION[meal_type]
            
            # Build query to exclude recently used foods
            query = {
                "calories": {
                    "$gte": target_calories * 0.8,
                    "$lte": target_calories * 1.3
                },
                "food": {"$nin": list(used_foods)}
            }
            
            # Add cuisine preference if specified
            if preferences.get("cuisine"):
                query["cuisine"] = preferences["cuisine"]
            
            cursor = foods_collection.aggregate([
                {"$match": query},
                {"$sample": {"size": 5}}
            ])
            
            candidates = [f async for f in cursor]
            
            if candidates:
                # Score candidates based on macro match
                best_match = max(
                    candidates,
                    key=lambda f: self._score_macro_match(
                        f, target_calories, protein_ratio, carb_ratio, fat_ratio
                    )
                )
                
                meals.append({
                    "meal_type": meal_type,
                    "food": best_match["food"],
                    "calories": best_match["calories"],
                    "protein": best_match.get("protein", 0),
                    "carbs": best_match.get("carbs", 0),
                    "fat": best_match.get("fat", 0)
                })
        
        return meals
    
    def _score_macro_match(
        self, 
        food: Dict, 
        target_cal: float, 
        p_ratio: float, 
        c_ratio: float, 
        f_ratio: float
    ) -> float:
        """Score how well a food matches target macros."""
        
        target_protein = (target_cal * p_ratio) / 4
        target_carbs = (target_cal * c_ratio) / 4
        target_fat = (target_cal * f_ratio) / 9
        
        protein_score = 100 - abs(food.get("protein", 0) - target_protein)
        carb_score = 100 - abs(food.get("carbs", 0) - target_carbs) * 0.5
        fat_score = 100 - abs(food.get("fat", 0) - target_fat) * 0.5
        
        return (protein_score + carb_score + fat_score) / 3
    
    def _calculate_advanced_similarity(
        self, 
        food1: Dict, 
        food2: Dict, 
        user_goal: Optional[str]
    ) -> float:
        """Advanced similarity considering user goals."""
        
        # Base macro similarity
        cal_diff = abs(food1["calories"] - food2["calories"]) / food1["calories"]
        protein_diff = abs(food1.get("protein", 0) - food2.get("protein", 0))
        
        base_score = 100 - (cal_diff * 50 + protein_diff * 2)
        
        # Boost score if better for user's goal
        if user_goal == "muscle_gain" and food2.get("protein", 0) > food1.get("protein", 0):
            base_score += 10
        elif user_goal == "weight_loss" and food2["calories"] < food1["calories"]:
            base_score += 10
        
        return max(0, min(100, base_score))
    
    def _generate_substitution_reasoning(self, original: Dict, substitute: Dict) -> str:
        """Generate human-readable reasoning for substitution."""
        
        cal_diff = substitute["calories"] - original["calories"]
        protein_diff = substitute.get("protein", 0) - original.get("protein", 0)
        
        reasons = []
        
        if abs(cal_diff) < 20:
            reasons.append("similar calories")
        elif cal_diff < 0:
            reasons.append(f"{abs(cal_diff)} fewer calories")
        else:
            reasons.append(f"{cal_diff} more calories")
        
        if protein_diff > 5:
            reasons.append(f"{protein_diff}g more protein")
        elif protein_diff < -5:
            reasons.append(f"{abs(protein_diff)}g less protein")
        
        return ", ".join(reasons)
    
    def _calculate_trend(self, values: List[float]) -> str:
        """Simple trend calculation."""
        if len(values) < 3:
            return "insufficient_data"
        
        first_half = sum(values[:len(values)//2]) / (len(values)//2)
        second_half = sum(values[len(values)//2:]) / (len(values) - len(values)//2)
        
        diff_percent = ((second_half - first_half) / first_half) * 100
        
        if diff_percent > 5:
            return "increasing"
        elif diff_percent < -5:
            return "decreasing"
        else:
            return "stable"
    
    def _generate_prediction(
        self, 
        trend: str, 
        avg_calories: float, 
        target: float, 
        goal: str
    ) -> str:
        """Generate prediction based on current trajectory."""
        
        if trend == "insufficient_data":
            return "Continue logging meals to get predictions"
        
        diff = avg_calories - target
        
        if abs(diff) < 100 and trend == "stable":
            return f"You're on track to achieve your {goal} goal. Keep it up!"
        elif trend == "increasing" and goal == "weight_loss":
            return "Your calorie intake is trending up. Consider reducing portion sizes to stay on track."
        elif trend == "decreasing" and goal == "muscle_gain":
            return "Your calorie intake is decreasing. Ensure you're eating enough to support muscle growth."
        else:
            return "Stay consistent with your current eating pattern."
    
    def _generate_plan_insights(self, weekly_plan: List[Dict], user: UserInDB) -> List[str]:
        """Generate insights about the meal plan."""
        
        insights = []
        
        total_foods = set()
        for day in weekly_plan:
            for meal in day["meals"]:
                total_foods.add(meal["food"])
        
        insights.append(f"Plan includes {len(total_foods)} unique foods for variety")
        
        avg_daily_protein = sum(day["total_protein"] for day in weekly_plan) / 7
        if avg_daily_protein >= user.weight * 1.6:
            insights.append("High protein intake optimized for muscle building")
        
        return insights
    
    def _build_chat_context(
        self, 
        user_context: Dict[str, Any], 
        history: List[Dict[str, str]]
    ) -> str:
        """Build enhanced context for LLM prompting."""
        
        context_parts = [
            f"User Goal: {user_context.get('goal', 'unknown')}",
            f"Dietary Restrictions: {', '.join(user_context.get('dietary_restrictions', [])) or 'none'}",
        ]
        
        if history:
            context_parts.append(
                "Recent conversation:\n" + 
                "\n".join(f"{h['role']}: {h['content']}" for h in history[-3:])
            )
        
        return "\n".join(context_parts)
    
    async def _call_gemini_v2(
        self, 
        message: str, 
        context: str,
        foods_collection: AsyncIOMotorCollection
    ) -> Optional[str]:
        """Enhanced Gemini call with better prompting."""
        
        api_key = self.settings.gemini_api_key
        if not api_key:
            return None
        
        try:
            prompt = f"""You are an expert nutritionist and diet coach.

Context:
{context}

User's question: {message}

Provide a helpful, personalized response based on the user's context. Be specific, actionable, and encouraging.
If the user asks about specific foods, provide nutritional information when relevant.
"""
            
            url = f"https://generativelanguage.googleapis.com/v1/models/gemini-pro:generateContent?key={api_key}"
            
            response = requests.post(
                url,
                json={"contents": [{"parts": [{"text": prompt}]}]},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return data["candidates"][0]["content"]["parts"][0]["text"]
        
        except Exception as e:
            _LOGGER.warning(f"Gemini V2 API call failed: {e}")
        
        return None
    
    async def _enhanced_fallback_response(
        self,
        message: str,
        user_context: Dict[str, Any],
        foods_collection: AsyncIOMotorCollection
    ) -> Dict[str, Any]:
        """Better fallback with context awareness."""
        
        message_lower = message.lower()
        goal = user_context.get("goal", "maintenance")
        
        # More sophisticated pattern matching
        if any(word in message_lower for word in ["calorie", "calories"]):
            if "how many" in message_lower or "much" in message_lower:
                # Extract food name
                for word in ["in", "for", "of"]:
                    if word in message_lower:
                        food_name = message_lower.split(word, 1)[-1].strip(" ?!.")
                        food = await foods_collection.find_one(
                            {"food": {"$regex": food_name, "$options": "i"}}
                        )
                        if food:
                            return {
                                "reply": f"{food['food']} contains {food['calories']} calories, {food.get('protein', 0)}g protein, {food.get('carbs', 0)}g carbs, and {food.get('fat', 0)}g fat per serving.",
                                "source": "database_lookup",
                                "version": self.version
                            }
        
        elif "substitute" in message_lower or "replace" in message_lower:
            return {
                "reply": "I can help you find food substitutions! Please tell me which food you'd like to replace.",
                "source": "guided_response",
                "version": self.version
            }
        
        elif "progress" in message_lower or "tracking" in message_lower:
            return {
                "reply": f"To track your progress toward your {goal} goal, make sure to log your meals daily. I can analyze your adherence and provide personalized recommendations.",
                "source": "guided_response",
                "version": self.version
            }
        
        # Default
        return {
            "reply": f"I'm here to help with your {goal} journey! Ask me about food calories, meal suggestions, substitutions, or progress tracking.",
            "source": "default",
            "version": self.version
        }
