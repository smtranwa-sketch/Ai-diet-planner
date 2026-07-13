# Smart AI Diet Planner - Production-Ready MLOps Architecture

A **production-ready AI-powered diet planning system** with enterprise-level architecture, MLOps monitoring, and versioned AI services. Built with clean architecture principles for scalability and maintainability.

## 🚀 What's New (v2.0)

This project has been transformed into a **professional-grade system** with.:

- ✅ **Clean AI Service Layer** - Versioned implementations (V1, V2) with factory pattern
- ✅ **MLOps Infrastructure** - Structured logging, metrics, feedback loops
- ✅ **Desktop-First API** - RESTful AI services ready for desktop/mobile apps
- ✅ **Production Deployment** - Docker Compose, Kubernetes, health checks
- ✅ **Comprehensive Docs** - Architecture, API flows, MLOps lifecycle

**📖 Read the full transformation:** [PROJECT_SUMMARY.md](./PROJECT_SUMMARY.md)

## ✨ Key Features

### Core Functionality
- **User Authentication**: Secure JWT-based authentication
- **Personalized Diet Plans**: AI-generated weekly meal plans based on user goals
- **Food Substitutions**: Intelligent alternative food recommendations
- **Progress Analytics**: Track adherence, analyze trends, get predictions
- **AI Chatbot**: Context-aware nutrition assistant powered by Gemini
- **Responsive UI**: Modern React + Tailwind CSS interface

### Advanced Features (New)
- **Versioned AI Services**: Multiple AI implementations with A/B testing capability
- **MLOps Monitoring**: Request tracking, performance metrics, error monitoring
- **Feedback System**: Collect user ratings to improve AI recommendations
- **Health Checks**: Kubernetes-ready liveness and readiness probes
- **Auto-scaling**: Horizontal pod autoscaling based on CPU/memory
- **Distributed Logging**: Structured JSON logs for debugging and analysis

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Python 3.11** - Latest Python features
- **MongoDB + Motor** - Async database operations
- **Uvicorn** - ASGI server
- **Google Gemini API** - LLM for conversational AI
- **Pydantic** - Data validation
- **JWT** - Secure authentication

### Frontend
- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Fast build tool
- **Tailwind CSS** - Utility-first styling
- **React Router** - Navigation

### MLOps & DevOps
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration
- **Kubernetes** - Container orchestration (production)
- **Prometheus** - Metrics collection
- **Grafana** - Monitoring dashboards
- **Redis** - Caching layer

### Architecture Patterns
- **Factory Pattern** - AI service versioning
- **Abstract Base Classes** - Clean interfaces
- **Dependency Injection** - Loose coupling
- **Decorator Pattern** - Performance monitoring
- **Repository Pattern** - Data access layer

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

Run the entire stack with one command:

```bash
# Clone the repository
git clone <your-repo-url>
cd Ai_Diet_Planner-main

# Create .env file
cp backend/.env.example backend/.env
# Edit backend/.env with your credentials

# Start everything
docker-compose up
```


### Option 2: Local Development

#### Backend
```bash
cd backend
pip install -r requirements.txt
python seed_foods.py  # First time only
uvicorn main:app --reload --port 8000
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

**📖 Detailed setup:** [QUICKSTART.md](./QUICKSTART.md)

---

## 📚 Documentation

- **[QUICKSTART.md](./QUICKSTART.md)** - Get up and running quickly
- **[ARCHITECTURE.md](./ARCHITECTURE.md)** - System design and architecture
- **[API_FLOW.md](./API_FLOW.md)** - API examples and integration guide
- **[MLOPS_LIFECYCLE.md](./MLOPS_LIFECYCLE.md)** - Production best practices
- **[PROJECT_SUMMARY.md](./PROJECT_SUMMARY.md)** - Transformation overview

---

## 🎯 Project Structure

```
Ai_Diet_Planner-main/
├── backend/
│   ├── ai_services/           # 🆕 Versioned AI logic
│   │   ├── base_ai_service.py
│   │   ├── diet_ai_service_v1.py
│   │   ├── diet_ai_service_v2.py
│   │   └── ai_service_factory.py
│   ├── mlops/                 # 🆕 Monitoring & logging
│   │   └── monitoring.py
│   ├── routes/
│   │   ├── ai_routes.py       # 🆕 AI services API
│   │   └── ... (existing routes)
│   ├── models/                # Data models
│   ├── utils/                 # Utilities
│   └── main.py                # FastAPI app
├── frontend/                  # React UI
├── monitoring/                # 🆕 Prometheus configs
├── k8s/                       # 🆕 Kubernetes manifests
├── docker-compose.yml         # 🆕 Full stack setup
└── docs/                      # 🆕 Comprehensive documentation
```

---

## 🔌 New AI Services API

### Generate Diet Plan
```bash
POST /api/v1/ai/diet-plan
{
  "preferences": {"cuisine": "mediterranean"},
  "ai_version": "v2"
}
```

### Get Food Substitutions
```bash
POST /api/v1/ai/substitutions
{
  "original_food": "chicken breast",
  "constraints": {"max_calories": 300}
}
```

### Analyze Progress
```bash
POST /api/v1/ai/progress
{
  "consumption_history": [...],
  "days": 7
}
```

### Chat with AI
```bash
POST /api/v1/ai/chat
{
  "message": "What foods are high in protein?",
  "conversation_history": []
}
```



---

## 📊 MLOps Features

### Monitoring
- **Structured Logging**: All AI operations logged with context
- **Performance Metrics**: Track latency, error rates, request volume
- **Health Checks**: Kubernetes-ready probes
- **Distributed Tracing**: Ready for OpenTelemetry

### Feedback Loop
```bash
POST /api/v1/ai/feedback
{
  "operation": "diet_plan",
  "rating": 5,
  "feedback_text": "Great recommendations!"
}
```

### Metrics Dashboard
```bash
GET /api/v1/ai/metrics
```

Returns performance data by AI version and operation type.

---

## 🚢 Deployment

### Docker
```bash
docker build -t diet-planner:latest ./backend
docker run -p 8000:8000 diet-planner:latest
```

### Kubernetes
```bash
kubectl apply -f k8s/backend-deployment.yaml
kubectl get pods
```

### Railway/Render
- Connect your GitHub repository
- Set environment variables
- Deploy automatically

**📖 Deployment guide:** [MLOPS_LIFECYCLE.md](./MLOPS_LIFECYCLE.md)

---

## 🎓 Interview Talking Points

### Architecture
> "Built with **clean service layer architecture** using abstract base classes and factory pattern for AI version management. This allows A/B testing different AI implementations without changing client code."

### MLOps
> "Implemented **production MLOps practices** including structured logging, performance metrics, feedback loops, and health checks. Can monitor AI performance and iterate based on real user data."

### Scalability
> "**Horizontally scalable** design with stateless backend, Kubernetes auto-scaling, Redis caching, and MongoDB replica sets. Can handle thousands of concurrent users."

**📖 Full interview guide:** [ARCHITECTURE.md](./ARCHITECTURE.md)

---

## 🧪 Testing

```bash
cd backend
pytest tests/ --cov=ai_services --cov=mlops
```

---

### Backend Setup

1.  **Navigate to the backend directory:**
    ```powershell
    cd backend
    ```
2.  **Create and activate a virtual environment:**
    ```powershell
    python -m venv .venv
    . .venv/Scripts/Activate.ps1
    ```
3.  **Install the required packages:**
    ```powershell
    pip install -r requirements.txt
    ```
4.  **Run the development server:**
    The API will be available at `http://127.0.0.1:8000`.
    ```powershell
    uvicorn main:app --reload
    ```

### Frontend Setup

1.  **Navigate to the frontend directory:**
    ```powershell
    cd frontend
    ```
2.  **Install the required packages:**
    ```powershell
    npm install
    ```
3.  **Run the development server:**
    The application will be available at `http://localhost:5173`.
    ```powershell
    npm run dev
    ```
    The frontend expects the backend to be running on `http://127.0.0.1:8000`.

## Deployment

The application is configured for deployment on **Vercel** (frontend) and **Railway** (backend). For detailed, step-by-step instructions, please refer to the [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) file.

