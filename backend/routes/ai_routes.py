"""
Refactored AI Routes - Desktop-first API architecture
All AI intelligence lives in the backend, desktop app only handles UI
"""

from fastapi import APIRouter, Depends, HTTPException, Header
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

from ai_services import AIServiceFactory
from database import get_database
from models.user_model import UserInDB
from utils.dependencies import get_current_user
from mlops import monitor_ai_operation, get_metrics_collector, get_feedback_collector

router = APIRouter(prefix="/api/v1/ai", tags=["AI Services"])


# Request/Response Models

class DietPlanRequest(BaseModel):
    """Request for generating a diet plan."""
    preferences: Optional[Dict[str, Any]] = Field(default={}, description="User preferences (cuisine, meal timing, etc.)")
    ai_version: Optional[str] = Field(default=None, description="AI service version to use (v1, v2)")


class DietPlanResponse(BaseModel):
    """Response containing generated diet plan."""
    plan: List[Dict[str, Any]]
    target_calories: float
    macro_targets: Optional[Dict[str, float]] = None
    insights: Optional[List[str]] = None
    generated_by: str
    generated_at: str


class FoodSubstitutionRequest(BaseModel):
    """Request for food substitution suggestions."""
    original_food: str = Field(..., description="Name of food to replace")
    constraints: Optional[Dict[str, Any]] = Field(default={}, description="Additional constraints (max_calories, vegan, etc.)")
    ai_version: Optional[str] = None


class FoodSubstitutionResponse(BaseModel):
    """Response with food substitution suggestions."""
    original: Dict[str, Any]
    substitutions: List[Dict[str, Any]]
    analysis: str
    version: str


class ProgressAnalysisRequest(BaseModel):
    """Request for progress analysis."""
    consumption_history: List[Dict[str, Any]] = Field(..., description="List of consumed meals")
    days: int = Field(default=7, description="Number of days to analyze")
    ai_version: Optional[str] = None


class ProgressAnalysisResponse(BaseModel):
    """Response with progress analysis."""
    adherence_score: float
    days_analyzed: int
    target_calories: float
    average_calories: float
    insights: List[Dict[str, Any]]
    trend: str
    prediction: str
    version: str


class ChatRequest(BaseModel):
    """Request for chatbot interaction."""
    message: str = Field(..., description="User's message")
    conversation_history: Optional[List[Dict[str, str]]] = Field(default=[], description="Previous conversation")
    ai_version: Optional[str] = None


class ChatResponse(BaseModel):
    """Response from chatbot."""
    reply: str
    source: str
    context_aware: Optional[bool] = False
    version: str


class FeedbackRequest(BaseModel):
    """User feedback on AI recommendations."""
    operation: str = Field(..., description="Which operation (diet_plan, substitution, chat)")
    rating: int = Field(..., ge=1, le=5, description="Rating from 1-5")
    feedback_text: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class MetricsResponse(BaseModel):
    """System metrics and performance data."""
    total_requests: int
    total_errors: int
    error_rate_percent: float
    average_latency_ms: float
    by_version: Dict[str, Any]
    by_operation: Dict[str, Any]


# Helper Functions

def _get_collections():
    """Get database collections."""
    db = get_database()
    return db["foods"], db["users"]


def _get_user_context(user: UserInDB) -> Dict[str, Any]:
    """Build user context for AI services."""
    return {
        "user_id": str(user.id),
        "goal": user.goal,
        "dietary_restrictions": user.dietary_restrictions or [],
        "activity_level": user.activity_level,
        "weight": user.weight,
        "height": user.height,
        "age": user.age
    }


# API Endpoints

@router.post("/diet-plan", response_model=DietPlanResponse)
async def generate_diet_plan(
    request: DietPlanRequest,
    current_user: UserInDB = Depends(get_current_user)
):
    """
    Generate a personalized weekly diet plan.
    
    **Desktop App Flow:**
    1. Desktop app sends user preferences
    2. Backend AI generates intelligent meal plan
    3. Desktop app displays the result beautifully
    
    All AI logic stays on the server.
    """
    
    try:
        # Get AI service (versioned)
        ai_service = AIServiceFactory.get_service(request.ai_version)
        
        # Get food database
        foods_collection, _ = _get_collections()
        
        # Generate plan using AI service
        result = await ai_service.generate_diet_plan(
            user=current_user,
            foods_collection=foods_collection,
            preferences=request.preferences
        )
        
        return DietPlanResponse(**result)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate diet plan: {str(e)}")


@router.post("/substitutions", response_model=FoodSubstitutionResponse)
async def suggest_food_substitution(
    request: FoodSubstitutionRequest,
    current_user: UserInDB = Depends(get_current_user)
):
    """
    Get intelligent food substitution suggestions.
    
    **Use Case:** User doesn't like a recommended food - get smart alternatives.
    
    **Desktop App Flow:**
    1. User clicks "Replace this food" in desktop UI
    2. Backend finds similar foods matching nutritional profile
    3. Desktop app shows alternatives with reasoning
    """
    
    try:
        ai_service = AIServiceFactory.get_service(request.ai_version)
        foods_collection, _ = _get_collections()
        
        user_context = _get_user_context(current_user)
        
        result = await ai_service.suggest_food_substitution(
            original_food=request.original_food,
            user_context=user_context,
            foods_collection=foods_collection,
            constraints=request.constraints
        )
        
        return FoodSubstitutionResponse(**result)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to find substitutions: {str(e)}")


@router.post("/progress", response_model=ProgressAnalysisResponse)
async def analyze_progress(
    request: ProgressAnalysisRequest,
    current_user: UserInDB = Depends(get_current_user)
):
    """
    Analyze user's diet adherence and progress.
    
    **Desktop App Flow:**
    1. Desktop app sends logged meal data
    2. Backend AI analyzes patterns, adherence, trends
    3. Desktop app visualizes insights with charts
    
    **Returns:** Adherence score, recommendations, predictions
    """
    
    try:
        ai_service = AIServiceFactory.get_service(request.ai_version)
        
        result = await ai_service.analyze_progress(
            user=current_user,
            consumption_history=request.consumption_history,
            days=request.days
        )
        
        return ProgressAnalysisResponse(**result)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to analyze progress: {str(e)}")


@router.post("/chat", response_model=ChatResponse)
async def chat_with_ai(
    request: ChatRequest,
    current_user: UserInDB = Depends(get_current_user)
):
    """
    Context-aware chatbot for diet and nutrition questions.
    
    **Desktop App Flow:**
    1. User types message in desktop chat interface
    2. Backend AI generates personalized response using user context
    3. Desktop app displays conversational reply
    
    **Intelligence:** Knows user's goals, restrictions, current plan
    """
    
    try:
        ai_service = AIServiceFactory.get_service(request.ai_version)
        foods_collection, _ = _get_collections()
        
        user_context = _get_user_context(current_user)
        
        result = await ai_service.chat_response(
            message=request.message,
            user_context=user_context,
            foods_collection=foods_collection,
            conversation_history=request.conversation_history
        )
        
        return ChatResponse(**result)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")


@router.post("/feedback")
async def submit_feedback(
    request: FeedbackRequest,
    current_user: UserInDB = Depends(get_current_user)
):
    """
    Submit feedback on AI recommendations.
    
    **MLOps Critical:** This data is used to:
    - Measure AI quality
    - Identify areas for improvement
    - Retrain models with user preferences
    
    **Desktop App:** Simple thumbs up/down or star rating
    """
    
    try:
        feedback_collector = get_feedback_collector()
        
        # Determine which AI version generated the recommendation
        ai_version = request.metadata.get("ai_version", "unknown") if request.metadata else "unknown"
        
        feedback_collector.record_feedback(
            user_id=str(current_user.id),
            operation=request.operation,
            service_version=ai_version,
            rating=request.rating,
            feedback_text=request.feedback_text,
            metadata=request.metadata
        )
        
        return {
            "message": "Thank you for your feedback!",
            "recorded_at": datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to record feedback: {str(e)}")


@router.get("/metrics", response_model=MetricsResponse)
async def get_system_metrics(
    current_user: UserInDB = Depends(get_current_user),
    admin_key: Optional[str] = Header(None)
):
    """
    Get AI system performance metrics.
    
    **MLOps Dashboard:** Monitor:
    - Request volume
    - Latency per AI version
    - Error rates
    - Performance by operation type
    
    **Requires admin access** (in production)
    """
    
    # In production: verify admin_key
    # For now, any authenticated user can see metrics
    
    try:
        metrics_collector = get_metrics_collector()
        summary = metrics_collector.get_summary()
        
        return MetricsResponse(**summary)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve metrics: {str(e)}")


@router.get("/versions")
async def get_available_versions():
    """
    Get list of available AI service versions.
    
    **Use Case:** 
    - Desktop app can let users choose AI version
    - A/B testing different versions
    - Gradual rollout of new AI
    """
    
    return {
        "versions": AIServiceFactory.get_available_versions(),
        "default": AIServiceFactory._default_version,
        "description": {
            "v1": "Original rule-based AI with Gemini fallback",
            "v2": "Enhanced context-aware AI with better recommendations"
        }
    }


@router.get("/health")
async def health_check():
    """
    Health check endpoint for monitoring and load balancers.
    
    **Desktop App:** Can check if backend is responsive
    **DevOps:** Used by Kubernetes/Docker health probes
    """
    
    return {
        "status": "healthy",
        "service": "AI Diet Planner - AI Services",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }
