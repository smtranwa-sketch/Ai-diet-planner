# API Flow Diagram & Sample Requests

## 🔄 Complete API Flow Examples

### Scenario 1: User Generates a Diet Plan

```mermaid
sequenceDiagram
    participant Desktop as Desktop App (Electron)
    participant API as Backend API
    participant AI as AI Service V2
    participant DB as MongoDB
    participant Log as MLOps Logger

    Desktop->>API: POST /api/v1/ai/diet-plan<br/>{preferences, ai_version: "v2"}
    API->>API: Verify JWT Token
    API->>AI: AIServiceFactory.get_service("v2")
    AI->>DB: Query foods collection
    DB-->>AI: Available foods
    AI->>AI: Calculate BMR, TDEE, macros
    AI->>AI: Generate 7-day meal plan
    AI->>AI: Ensure variety (no repeats)
    AI-->>API: {plan, targets, insights}
    API->>Log: Log operation (latency, success)
    API-->>Desktop: 200 OK + Diet Plan JSON
    Desktop->>Desktop: Display beautiful UI
```

#### Request
```http
POST /api/v1/ai/diet-plan HTTP/1.1
Host: api.dietplanner.com
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "preferences": {
    "cuisine": "mediterranean",
    "avoid_foods": ["shellfish"],
    "meal_timing": "3_meals_per_day"
  },
  "ai_version": "v2"
}
```

#### Response
```json
{
  "plan": [
    {
      "day": "Monday",
      "meals": [
        {
          "meal_type": "breakfast",
          "food": "Greek yogurt with berries and honey",
          "calories": 320,
          "protein": 18,
          "carbs": 45,
          "fat": 8
        },
        {
          "meal_type": "lunch",
          "food": "Grilled salmon with quinoa and vegetables",
          "calories": 520,
          "protein": 42,
          "carbs": 48,
          "fat": 18
        },
        {
          "meal_type": "dinner",
          "food": "Mediterranean chicken with roasted vegetables",
          "calories": 480,
          "protein": 38,
          "carbs": 35,
          "fat": 20
        },
        {
          "meal_type": "snacks",
          "food": "Hummus with carrot sticks",
          "calories": 180,
          "protein": 6,
          "carbs": 22,
          "fat": 8
        }
      ],
      "total_calories": 1500,
      "total_protein": 104,
      "total_carbs": 150,
      "total_fat": 54
    }
    // ... Tuesday through Sunday
  ],
  "target_calories": 1500,
  "macro_targets": {
    "protein_g": 131,
    "carbs_g": 169,
    "fat_g": 42
  },
  "insights": [
    "Plan includes 21 unique foods for variety",
    "High protein intake optimized for muscle building"
  ],
  "generated_by": "v2",
  "generated_at": "2026-01-01T10:30:00Z",
  "features": ["variety_optimization", "macro_precision", "goal_aligned"]
}
```

---

### Scenario 2: User Requests Food Substitution

```mermaid
sequenceDiagram
    participant Desktop as Desktop App
    participant API as Backend API
    participant AI as AI Service V2
    participant DB as MongoDB

    Desktop->>API: POST /api/v1/ai/substitutions<br/>{original_food: "salmon"}
    API->>AI: suggest_food_substitution()
    AI->>DB: Find original food
    DB-->>AI: Salmon nutritional data
    AI->>DB: Query similar foods<br/>(calories ±20%, dietary restrictions)
    DB-->>AI: List of candidates
    AI->>AI: Score each by similarity & user goals
    AI->>AI: Generate reasoning for each
    AI-->>API: Top 3 substitutions with reasoning
    API-->>Desktop: 200 OK + Substitutions
    Desktop->>Desktop: Show "Replace with..." options
```

#### Request
```http
POST /api/v1/ai/substitutions HTTP/1.1
Host: api.dietplanner.com
Authorization: Bearer eyJhbGci...
Content-Type: application/json

{
  "original_food": "grilled salmon",
  "constraints": {
    "max_calories": 550,
    "must_be_high_protein": true
  },
  "ai_version": "v2"
}
```

#### Response
```json
{
  "original": {
    "name": "Grilled salmon",
    "calories": 520,
    "protein": 42
  },
  "substitutions": [
    {
      "name": "Grilled tuna steak",
      "calories": 510,
      "protein": 46,
      "carbs": 0,
      "fat": 16,
      "similarity_score": 95,
      "reasoning": "similar calories, 4g more protein"
    },
    {
      "name": "Baked cod with herbs",
      "calories": 480,
      "protein": 40,
      "carbs": 2,
      "fat": 12,
      "similarity_score": 88,
      "reasoning": "40 fewer calories, similar protein"
    },
    {
      "name": "Grilled chicken breast",
      "calories": 495,
      "protein": 45,
      "carbs": 0,
      "fat": 14,
      "similarity_score": 85,
      "reasoning": "25 fewer calories, 3g more protein"
    }
  ],
  "analysis": "Found 8 alternatives matching your nutritional needs and dietary preferences",
  "version": "v2"
}
```

---

### Scenario 3: Progress Analysis

```mermaid
sequenceDiagram
    participant Desktop as Desktop App
    participant API as Backend API
    participant AI as AI Service V2
    participant Metrics as Metrics Collector

    Desktop->>Desktop: Collect last 7 days of logged meals
    Desktop->>API: POST /api/v1/ai/progress<br/>{consumption_history, days: 7}
    API->>AI: analyze_progress()
    AI->>AI: Calculate adherence score
    AI->>AI: Analyze trends (increasing/decreasing)
    AI->>AI: Compare actual vs target calories/macros
    AI->>AI: Generate personalized insights
    AI->>AI: Create prediction based on trajectory
    AI-->>API: Analysis with recommendations
    API->>Metrics: Record analysis request
    API-->>Desktop: 200 OK + Analysis
    Desktop->>Desktop: Display charts, progress bars, insights
```

#### Request
```http
POST /api/v1/ai/progress HTTP/1.1
Host: api.dietplanner.com
Authorization: Bearer eyJhbGci...
Content-Type: application/json

{
  "consumption_history": [
    {"date": "2026-01-01", "calories": 1520, "protein": 105, "carbs": 155, "fat": 52},
    {"date": "2026-01-02", "calories": 1480, "protein": 98, "carbs": 160, "fat": 48},
    {"date": "2026-01-03", "calories": 1550, "protein": 110, "carbs": 150, "fat": 55},
    {"date": "2026-01-04", "calories": 1600, "protein": 115, "carbs": 158, "fat": 58},
    {"date": "2026-01-05", "calories": 1490, "protein": 102, "carbs": 152, "fat": 50},
    {"date": "2026-01-06", "calories": 1510, "protein": 108, "carbs": 148, "fat": 54},
    {"date": "2026-01-07", "calories": 1530, "protein": 112, "carbs": 153, "fat": 51}
  ],
  "days": 7,
  "ai_version": "v2"
}
```

#### Response
```json
{
  "adherence_score": 85.71,
  "days_analyzed": 7,
  "target_calories": 1500,
  "average_calories": 1525.71,
  "average_protein": 107.14,
  "calorie_variance": 120,
  "trend": "stable",
  "insights": [
    {
      "type": "positive",
      "message": "Excellent adherence! You're consistently meeting your nutritional goals."
    },
    {
      "type": "suggestion",
      "message": "Your protein intake is strong at 107g/day, supporting your muscle gain goal."
    }
  ],
  "prediction": "You're on track to achieve your muscle_gain goal. Keep it up!",
  "version": "v2"
}
```

---

### Scenario 4: Chatbot Interaction

```mermaid
sequenceDiagram
    participant Desktop as Desktop App
    participant API as Backend API
    participant AI as AI Service V2
    participant Gemini as Gemini API
    participant DB as MongoDB

    Desktop->>API: POST /api/v1/ai/chat<br/>{message: "How much protein in eggs?"}
    API->>AI: chat_response(message, user_context)
    AI->>AI: Build enhanced context with user goals
    AI->>Gemini: Generate response with context
    Gemini-->>AI: Enhanced natural response
    
    alt Gemini fails
        AI->>DB: Lookup food in database
        DB-->>AI: Nutritional data
        AI->>AI: Generate structured response
    end
    
    AI-->>API: {reply, source, context_aware: true}
    API-->>Desktop: 200 OK + Chat response
    Desktop->>Desktop: Display in chat bubble
```

#### Request
```http
POST /api/v1/ai/chat HTTP/1.1
Host: api.dietplanner.com
Authorization: Bearer eyJhbGci...
Content-Type: application/json

{
  "message": "I don't like salmon. What can I eat instead that's healthy?",
  "conversation_history": [
    {"role": "user", "content": "Can you help me with my meal plan?"},
    {"role": "assistant", "content": "Of course! I can help you adjust your meals..."}
  ],
  "ai_version": "v2"
}
```

#### Response
```json
{
  "reply": "Great question! Since you're working on muscle gain and prefer alternatives to salmon, I recommend:\n\n1. **Grilled Tuna** - Similar omega-3 content, 46g protein per serving\n2. **Chicken Breast** - Lean protein, versatile, 45g protein\n3. **Tofu (firm)** - Plant-based, 20g protein, great for variety\n\nAll of these match your protein targets and fit your Mediterranean cuisine preference. Would you like me to update your meal plan?",
  "source": "gemini_v2",
  "context_aware": true,
  "version": "v2"
}
```

---

### Scenario 5: Feedback Submission

```mermaid
sequenceDiagram
    participant Desktop as Desktop App
    participant API as Backend API
    participant Feedback as Feedback Collector
    participant Storage as Database/Queue

    Desktop->>Desktop: User rates meal plan (5 stars)
    Desktop->>API: POST /api/v1/ai/feedback<br/>{rating: 5, operation: "diet_plan"}
    API->>Feedback: record_feedback()
    Feedback->>Storage: Store feedback with metadata
    Storage-->>Feedback: Confirmation
    Feedback->>Feedback: Calculate avg rating
    Feedback-->>API: Success
    API-->>Desktop: 200 OK + Thank you message
    Desktop->>Desktop: Show "Thanks for feedback!" toast
```

#### Request
```http
POST /api/v1/ai/feedback HTTP/1.1
Host: api.dietplanner.com
Authorization: Bearer eyJhbGci...
Content-Type: application/json

{
  "operation": "diet_plan",
  "rating": 5,
  "feedback_text": "Love the variety! The Mediterranean foods are perfect for my tastes.",
  "metadata": {
    "ai_version": "v2",
    "plan_date": "2026-01-01",
    "user_goal": "muscle_gain"
  }
}
```

#### Response
```json
{
  "message": "Thank you for your feedback!",
  "recorded_at": "2026-01-01T10:35:22Z"
}
```

---

### Scenario 6: Metrics Dashboard (Admin)

```mermaid
sequenceDiagram
    participant Admin as Admin Dashboard
    participant API as Backend API
    participant Metrics as Metrics Collector

    Admin->>API: GET /api/v1/ai/metrics
    API->>Metrics: get_summary()
    Metrics->>Metrics: Aggregate all collected metrics
    Metrics-->>API: Summary with breakdowns
    API-->>Admin: 200 OK + Metrics data
    Admin->>Admin: Display charts and graphs
```

#### Request
```http
GET /api/v1/ai/metrics HTTP/1.1
Host: api.dietplanner.com
Authorization: Bearer eyJhbGci...
X-Admin-Key: your-admin-key
```

#### Response
```json
{
  "total_requests": 15847,
  "total_errors": 132,
  "error_rate_percent": 0.83,
  "average_latency_ms": 1250.45,
  "by_version": {
    "v1": {
      "requests": 8934,
      "avg_latency_ms": 980.23,
      "error_rate_percent": 1.2
    },
    "v2": {
      "requests": 6913,
      "avg_latency_ms": 1450.67,
      "error_rate_percent": 0.4
    }
  },
  "by_operation": {
    "generate_diet_plan": {
      "requests": 5432,
      "avg_latency_ms": 1850.34,
      "error_rate_percent": 0.6
    },
    "suggest_food_substitution": {
      "requests": 3821,
      "avg_latency_ms": 650.12,
      "error_rate_percent": 0.3
    },
    "analyze_progress": {
      "requests": 2134,
      "avg_latency_ms": 980.45,
      "error_rate_percent": 0.5
    },
    "chat_response": {
      "requests": 4460,
      "avg_latency_ms": 1250.78,
      "error_rate_percent": 1.5
    }
  }
}
```

---

## 🔐 Authentication Flow

```mermaid
sequenceDiagram
    participant Desktop as Desktop App
    participant API as Auth API
    participant DB as MongoDB
    participant JWT as JWT Handler

    Desktop->>API: POST /auth/login<br/>{email, password}
    API->>DB: Find user by email
    DB-->>API: User document
    API->>API: Verify password (bcrypt)
    API->>JWT: Generate JWT token
    JWT-->>API: Signed token
    API-->>Desktop: 200 OK + {token, user}
    Desktop->>Desktop: Store token in secure storage
    
    Note over Desktop,API: All subsequent requests include token
    
    Desktop->>API: POST /api/v1/ai/diet-plan<br/>Authorization: Bearer {token}
    API->>JWT: Verify token
    JWT-->>API: User ID from token
    API->>DB: Get user profile
    DB-->>API: User data
    API->>API: Process request with user context
```

---

## 🎯 Desktop App Integration Example

### TypeScript/React Desktop App

```typescript
// api/dietPlanner.ts
import axios from 'axios';

const API_BASE = 'https://api.dietplanner.com';

export class DietPlannerAPI {
  private token: string;

  constructor(token: string) {
    this.token = token;
  }

  private getHeaders() {
    return {
      'Authorization': `Bearer ${this.token}`,
      'Content-Type': 'application/json'
    };
  }

  async generateDietPlan(preferences: any, aiVersion: string = 'v2') {
    const response = await axios.post(
      `${API_BASE}/api/v1/ai/diet-plan`,
      { preferences, ai_version: aiVersion },
      { headers: this.getHeaders() }
    );
    return response.data;
  }

  async getFoodSubstitutions(originalFood: string, constraints?: any) {
    const response = await axios.post(
      `${API_BASE}/api/v1/ai/substitutions`,
      { original_food: originalFood, constraints },
      { headers: this.getHeaders() }
    );
    return response.data;
  }

  async analyzeProgress(consumptionHistory: any[], days: number = 7) {
    const response = await axios.post(
      `${API_BASE}/api/v1/ai/progress`,
      { consumption_history: consumptionHistory, days },
      { headers: this.getHeaders() }
    );
    return response.data;
  }

  async chat(message: string, history?: any[]) {
    const response = await axios.post(
      `${API_BASE}/api/v1/ai/chat`,
      { message, conversation_history: history },
      { headers: this.getHeaders() }
    );
    return response.data;
  }

  async submitFeedback(operation: string, rating: number, text?: string) {
    await axios.post(
      `${API_BASE}/api/v1/ai/feedback`,
      { operation, rating, feedback_text: text },
      { headers: this.getHeaders() }
    );
  }
}

// Usage in React component
const DietPlanScreen = () => {
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(false);
  const api = new DietPlannerAPI(localStorage.getItem('token'));

  const generatePlan = async () => {
    setLoading(true);
    try {
      const result = await api.generateDietPlan({
        cuisine: 'mediterranean',
        meal_timing: '3_meals_per_day'
      }, 'v2');
      setPlan(result);
    } catch (error) {
      console.error('Failed to generate plan:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <button onClick={generatePlan} disabled={loading}>
        {loading ? 'Generating...' : 'Generate New Plan'}
      </button>
      {plan && <DietPlanView plan={plan} />}
    </div>
  );
};
```

---

## 📊 MLOps Workflow

```mermaid
graph LR
    A[User Request] --> B[Backend API]
    B --> C[AI Service]
    C --> D[Generate Result]
    D --> E[Log Operation]
    D --> F[Record Metrics]
    D --> G[Return to User]
    G --> H[User Provides Feedback]
    H --> I[Feedback Collector]
    
    E --> J[Log Storage]
    F --> K[Metrics Dashboard]
    I --> L[Analysis System]
    
    J --> M[Debug Issues]
    K --> N[Monitor Performance]
    L --> O[Improve AI]
    
    O --> P[Deploy V3]
    P --> B
```

---

## 🎯 Summary

This API architecture provides:

✅ **Clear separation** between UI (desktop app) and intelligence (backend)  
✅ **Version management** for A/B testing and gradual rollouts  
✅ **Full observability** with logging, metrics, and feedback  
✅ **Scalable design** that can handle production traffic  
✅ **Developer-friendly** with clear documentation and examples  

Perfect for explaining in interviews and building production systems! 🚀
