"""
Base AI Service - Abstract interface for all AI services
Ensures consistency and provides common functionality
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorCollection

from models.user_model import UserInDB
from models.food_model import FoodInDB


class BaseAIService(ABC):
    """
    Abstract base class for AI services.
    All AI logic must implement this interface for consistency.
    """
    
    def __init__(self, version: str):
        self.version = version
        self.created_at = datetime.utcnow()
    
    @abstractmethod
    async def generate_diet_plan(
        self,
        user: UserInDB,
        foods_collection: AsyncIOMotorCollection,
        preferences: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate a personalized diet plan for a user.
        
        Args:
            user: User profile with goals, restrictions, etc.
            foods_collection: MongoDB collection of available foods
            preferences: Optional user preferences (cuisine type, meal timing, etc.)
            
        Returns:
            Dict with weekly meal plan and nutritional breakdown
        """
        pass
    
    @abstractmethod
    async def suggest_food_substitution(
        self,
        original_food: str,
        user_context: Dict[str, Any],
        foods_collection: AsyncIOMotorCollection,
        constraints: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Suggest alternative foods that match nutritional profile.
        
        Args:
            original_food: Name of food to replace
            user_context: User goals, allergies, preferences
            foods_collection: Available foods database
            constraints: Additional constraints (max calories, must be vegan, etc.)
            
        Returns:
            Dict with list of suggested foods and reasoning
        """
        pass
    
    @abstractmethod
    async def analyze_progress(
        self,
        user: UserInDB,
        consumption_history: List[Dict[str, Any]],
        days: int = 7
    ) -> Dict[str, Any]:
        """
        Analyze user's diet adherence and progress towards goals.
        
        Args:
            user: User profile
            consumption_history: List of meals consumed over time
            days: Number of days to analyze
            
        Returns:
            Dict with metrics, insights, and recommendations
        """
        pass
    
    @abstractmethod
    async def chat_response(
        self,
        message: str,
        user_context: Dict[str, Any],
        foods_collection: AsyncIOMotorCollection,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Generate context-aware chatbot response.
        
        Args:
            message: User's message
            user_context: User profile and current state
            foods_collection: Food database for lookups
            conversation_history: Previous messages for context
            
        Returns:
            Dict with reply and any structured data (food suggestions, etc.)
        """
        pass
    
    def get_version_info(self) -> Dict[str, str]:
        """Return version and metadata about this AI service."""
        return {
            "version": self.version,
            "created_at": self.created_at.isoformat(),
            "service_type": self.__class__.__name__
        }
