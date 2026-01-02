# Quick Start Guide

## 🚀 Getting Started with the Enhanced AI Diet Planner

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- MongoDB (or use Docker)
- Node.js 18+ (for frontend)
- Git

---

## 📦 Installation

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd Ai_Diet_Planner-main
```

### 2. Set Up Environment Variables

Create a `.env` file in the `backend/` directory:

```env
# Database
MONGODB_URI=mongodb://localhost:27017/diet_planner

# Security
JWT_SECRET=your-super-secret-jwt-key-change-this-in-production

# AI Services
GEMINI_API_KEY=your-gemini-api-key-here

# App Config
ENVIRONMENT=development
LOG_LEVEL=INFO
```

### 3. Install Dependencies

#### Backend
```bash
cd backend
pip install -r requirements.txt
```

#### Frontend
```bash
cd frontend
npm install
```

---

## 🐳 Running with Docker Compose (Recommended)

The easiest way to run the entire stack:

```bash
# From project root
docker-compose up

# Run in detached mode
docker-compose up -d

# View logs
docker-compose logs -f backend
```

This starts:
- **Backend API**: http://localhost:8000
- **Frontend**: http://localhost:5173
- **MongoDB**: localhost:27017
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3001 (admin/admin)
- **Redis**: localhost:6379

---

## 💻 Running Locally (Development)

### Start Backend

```bash
cd backend

# Seed the database (first time only)
python seed_foods.py

# Run the API
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API will be available at: http://localhost:8000

### Start Frontend

```bash
cd frontend
npm run dev
```

Frontend will be available at: http://localhost:5173

---

## 🧪 Testing the New AI Services

### 1. Register a User

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "Test123!",
    "name": "Test User",
    "age": 30,
    "weight": 70,
    "height": 175,
    "gender": "male",
    "goal": "muscle_gain",
    "activity_level": "moderate"
  }'
```

### 2. Login

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "Test123!"
  }'
```

Save the returned JWT token for subsequent requests.

### 3. Generate a Diet Plan (V2 AI)

```bash
curl -X POST http://localhost:8000/api/v1/ai/diet-plan \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "preferences": {
      "cuisine": "mediterranean"
    },
    "ai_version": "v2"
  }'
```

### 4. Get Food Substitutions

```bash
curl -X POST http://localhost:8000/api/v1/ai/substitutions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "original_food": "chicken breast",
    "constraints": {
      "max_calories": 300
    }
  }'
```

### 5. Analyze Progress

```bash
curl -X POST http://localhost:8000/api/v1/ai/progress \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "consumption_history": [
      {"date": "2026-01-01", "calories": 1500, "protein": 100, "carbs": 150, "fat": 50}
    ],
    "days": 7
  }'
```

### 6. Chat with AI

```bash
curl -X POST http://localhost:8000/api/v1/ai/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "message": "What are some high protein foods?",
    "conversation_history": []
  }'
```

### 7. Submit Feedback

```bash
curl -X POST http://localhost:8000/api/v1/ai/feedback \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "operation": "diet_plan",
    "rating": 5,
    "feedback_text": "Great recommendations!"
  }'
```

### 8. Check Metrics

```bash
curl -X GET http://localhost:8000/api/v1/ai/metrics \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

---

## 📊 Viewing Monitoring Dashboards

### Prometheus

1. Open http://localhost:9090
2. Try queries:
   ```
   rate(ai_requests_total[5m])
   histogram_quantile(0.95, ai_request_latency_seconds)
   ```

### Grafana

1. Open http://localhost:3001
2. Login: admin / admin
3. Import dashboard from `monitoring/grafana/dashboards/`

---

## 📖 API Documentation

### Interactive API Docs

Once the backend is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These provide interactive documentation where you can test all endpoints.

---

## 🛠️ Development Workflow

### Adding a New AI Feature

1. **Create a new method in the AI service**:
   ```python
   # backend/ai_services/diet_ai_service_v2.py
   
   async def recommend_meal_timing(self, user: UserInDB) -> Dict[str, Any]:
       # Your logic here
       pass
   ```

2. **Add to base class** (if needed for all versions):
   ```python
   # backend/ai_services/base_ai_service.py
   
   @abstractmethod
   async def recommend_meal_timing(self, user: UserInDB) -> Dict[str, Any]:
       pass
   ```

3. **Create API endpoint**:
   ```python
   # backend/routes/ai_routes.py
   
   @router.post("/meal-timing")
   async def get_meal_timing(
       current_user: UserInDB = Depends(get_current_user)
   ):
       ai_service = AIServiceFactory.get_service()
       return await ai_service.recommend_meal_timing(current_user)
   ```

4. **Test locally**:
   ```bash
   pytest tests/test_ai_services.py -v
   ```

5. **Deploy** (if tests pass)

### Creating V3 AI Service

1. **Create new file**:
   ```python
   # backend/ai_services/diet_ai_service_v3.py
   
   from .diet_ai_service_v2 import DietAIServiceV2
   
   class DietAIServiceV3(DietAIServiceV2):
       def __init__(self):
           super().__init__()
           self.version = "v3"
           # Load ML model
           self.model = self._load_model()
       
       async def generate_diet_plan(self, user, foods, prefs):
           # Use ML model for better recommendations
           pass
   ```

2. **Register in factory**:
   ```python
   # backend/ai_services/ai_service_factory.py
   
   from .diet_ai_service_v3 import DietAIServiceV3
   
   service_map = {
       "v1": DietAIServiceV1,
       "v2": DietAIServiceV2,
       "v3": DietAIServiceV3,  # Add this
   }
   ```

3. **Test with A/B testing**:
   ```python
   # 50% V2, 50% V3
   import random
   
   version = "v3" if random.random() < 0.5 else "v2"
   ai_service = AIServiceFactory.get_service(version)
   ```

---

## 🧪 Running Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=ai_services --cov=mlops --cov-report=html

# Run specific test file
pytest tests/test_ai_services.py -v

# Run specific test
pytest tests/test_ai_services.py::test_diet_plan_generation -v
```

---

## 🚢 Deployment

### Deploy to Railway

1. Install Railway CLI:
   ```bash
   npm install -g @railway/cli
   ```

2. Login and deploy:
   ```bash
   railway login
   railway init
   railway up
   ```

3. Set environment variables:
   ```bash
   railway variables set MONGODB_URI="your-mongodb-uri"
   railway variables set JWT_SECRET="your-secret"
   railway variables set GEMINI_API_KEY="your-key"
   ```

### Deploy to Render

1. Create `render.yaml` (already included)
2. Connect your GitHub repo
3. Set environment variables in Render dashboard
4. Deploy automatically on push

### Deploy to Kubernetes

```bash
# Build and push image
docker build -t your-registry/diet-planner:latest ./backend
docker push your-registry/diet-planner:latest

# Deploy to K8s
kubectl apply -f k8s/backend-deployment.yaml

# Check status
kubectl get pods
kubectl get services

# View logs
kubectl logs -f deployment/diet-planner-backend
```

---

## 🐛 Troubleshooting

### Issue: MongoDB Connection Failed

**Solution**:
```bash
# Check if MongoDB is running
docker ps | grep mongo

# Or start MongoDB
docker run -d -p 27017:27017 mongo:7.0
```

### Issue: Import Errors

**Solution**:
```bash
# Make sure you're in the backend directory
cd backend

# Reinstall dependencies
pip install -r requirements.txt

# Or use virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Issue: Gemini API Not Working

**Solution**:
The system has fallback logic. If Gemini fails:
1. Check your API key in `.env`
2. Verify API quota at https://aistudio.google.com
3. The system will use rule-based responses as fallback

### Issue: Docker Compose Fails

**Solution**:
```bash
# Stop all containers
docker-compose down

# Remove volumes
docker-compose down -v

# Rebuild
docker-compose build --no-cache

# Start fresh
docker-compose up
```

---

## 📚 Next Steps

1. **Read the architecture docs**: [ARCHITECTURE.md](./ARCHITECTURE.md)
2. **Understand API flows**: [API_FLOW.md](./API_FLOW.md)
3. **Learn MLOps practices**: [MLOPS_LIFECYCLE.md](./MLOPS_LIFECYCLE.md)
4. **Build desktop app**: Follow Electron integration guide
5. **Add ML model**: Integrate PyTorch/TensorFlow models

---

## 💡 Tips

- Use **V2 AI** by default for best results
- Monitor **metrics endpoint** to track performance
- Collect **user feedback** to improve AI
- Use **Docker Compose** for consistent dev environment
- Check **logs** regularly during development

---

## 🎓 Learning Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [MongoDB with Python](https://www.mongodb.com/docs/drivers/motor/)
- [MLOps Best Practices](https://ml-ops.org/)
- [Kubernetes Basics](https://kubernetes.io/docs/tutorials/)
- [Prometheus Monitoring](https://prometheus.io/docs/introduction/overview/)

---

## ❓ Need Help?

- Check the [ARCHITECTURE.md](./ARCHITECTURE.md) for system design
- Review [API_FLOW.md](./API_FLOW.md) for API examples
- Read [MLOPS_LIFECYCLE.md](./MLOPS_LIFECYCLE.md) for deployment

---

**Happy Coding! 🚀**
