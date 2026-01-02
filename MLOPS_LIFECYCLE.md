# MLOps Lifecycle & Best Practices

## 📋 Table of Contents
1. [MLOps Overview](#mlops-overview)
2. [Development Lifecycle](#development-lifecycle)
3. [Model Versioning](#model-versioning)
4. [Monitoring & Observability](#monitoring--observability)
5. [Continuous Integration/Deployment](#continuous-integrationdeployment)
6. [Production Best Practices](#production-best-practices)
7. [Incident Response](#incident-response)

---

## 🎯 MLOps Overview

### What is MLOps?

**MLOps** (Machine Learning Operations) is the practice of applying DevOps principles to machine learning systems. It focuses on:

- **Automation**: CI/CD for ML models
- **Monitoring**: Track model performance in production
- **Versioning**: Manage model and data versions
- **Reproducibility**: Ensure consistent results
- **Scalability**: Handle production workloads

### Why MLOps Matters for This Project

Even though we're not using traditional ML models (yet), we implement MLOps principles:

1. **AI Logic Versioning**: Multiple AI implementations (V1, V2)
2. **Performance Monitoring**: Track latency, errors, usage
3. **Feedback Loops**: Collect user feedback for improvement
4. **A/B Testing**: Compare different AI versions
5. **Observability**: Full logging and metrics

---

## 🔄 Development Lifecycle

### Phase 1: Development

```mermaid
graph LR
    A[Develop AI Logic] --> B[Unit Tests]
    B --> C[Local Testing]
    C --> D[Code Review]
    D --> E[Merge to Main]
```

**Activities**:
- Write AI service logic
- Create test cases
- Test with sample data
- Document changes

**Tools**:
- Git for version control
- pytest for testing
- Docker for local environment

### Phase 2: Staging

```mermaid
graph LR
    A[Deploy to Staging] --> B[Integration Tests]
    B --> C[Load Testing]
    C --> D[Performance Validation]
    D --> E[Approval]
```

**Activities**:
- Deploy to staging environment
- Run integration tests
- Simulate production load
- Validate performance metrics

**Checklist**:
- ✅ All tests pass
- ✅ Latency < 2 seconds (p95)
- ✅ Error rate < 1%
- ✅ Documentation updated

### Phase 3: Production Deployment

```mermaid
graph LR
    A[Canary Deployment] --> B[Monitor Metrics]
    B --> C{Metrics OK?}
    C -->|Yes| D[Gradual Rollout]
    C -->|No| E[Rollback]
    D --> F[100% Traffic]
```

**Deployment Strategy**:

#### Step 1: Canary (5% traffic)
```bash
# Deploy V2 to 5% of users
kubectl set image deployment/backend backend=diet-planner:v2 --record
kubectl scale deployment/backend-v2 --replicas=1
```

#### Step 2: Monitor for 24 hours
- Watch error rates
- Compare latency to V1
- Check user feedback

#### Step 3: Gradual Rollout
```
Day 1: 5% V2, 95% V1
Day 2: 25% V2, 75% V1
Day 3: 50% V2, 50% V1
Day 4: 75% V2, 25% V1
Day 5: 100% V2
```

### Phase 4: Monitoring & Optimization

```mermaid
graph LR
    A[Collect Metrics] --> B[Analyze Performance]
    B --> C[Identify Issues]
    C --> D[Implement Fixes]
    D --> E[Deploy V2.1]
    E --> A
```

**Continuous Improvement**:
- Monitor user feedback
- Analyze error logs
- Optimize slow operations
- Update based on usage patterns

---

## 📦 Model Versioning

### Semantic Versioning for AI Services

Format: `MAJOR.MINOR.PATCH`

- **MAJOR**: Breaking changes (e.g., V1 → V2)
- **MINOR**: New features, backwards compatible
- **PATCH**: Bug fixes, performance improvements

**Example**:
```
v1.0.0 - Initial release
v1.1.0 - Added meal variety optimization
v1.1.1 - Fixed calorie calculation bug
v2.0.0 - Complete rewrite with context awareness
v2.1.0 - Added trend analysis
v2.1.1 - Performance optimization
```

### Version Management in Code

```python
# ai_services/ai_service_factory.py

class AIServiceFactory:
    _services = {
        "v1.0.0": DietAIServiceV1_0_0,
        "v1.1.0": DietAIServiceV1_1_0,
        "v2.0.0": DietAIServiceV2_0_0,
        "v2.1.0": DietAIServiceV2_1_0,
    }
    
    # Aliases for convenience
    _aliases = {
        "v1": "v1.1.0",  # Latest V1
        "v2": "v2.1.0",  # Latest V2
        "latest": "v2.1.0",
        "stable": "v1.1.0"
    }
```

### Git Tags for Versions

```bash
# Tag a release
git tag -a v2.1.0 -m "Version 2.1.0: Added progress trends"
git push origin v2.1.0

# Build Docker image with version
docker build -t diet-planner:v2.1.0 .
docker tag diet-planner:v2.1.0 diet-planner:latest
```

### Database Schema Versioning

```python
# migrations/002_add_version_tracking.py

from pymongo import UpdateMany

async def migrate_up(db):
    """Add version field to meal_plans collection"""
    await db.meal_plans.update_many(
        {"version": {"$exists": False}},
        {"$set": {"version": "v1.0.0", "migrated_at": datetime.utcnow()}}
    )

async def migrate_down(db):
    """Rollback migration"""
    await db.meal_plans.update_many(
        {},
        {"$unset": {"version": "", "migrated_at": ""}}
    )
```

---

## 📊 Monitoring & Observability

### The Three Pillars of Observability

#### 1. Metrics (What is happening?)

**Key Metrics to Track**:

```python
# Example metrics
{
    "service_health": {
        "requests_per_second": 125,
        "average_latency_ms": 1250,
        "error_rate_percent": 0.5,
        "cpu_usage_percent": 45,
        "memory_usage_mb": 512
    },
    "ai_performance": {
        "v1_requests": 5000,
        "v2_requests": 7500,
        "v1_avg_latency": 980,
        "v2_avg_latency": 1450,
        "v1_error_rate": 1.2,
        "v2_error_rate": 0.4
    },
    "business_metrics": {
        "diet_plans_generated": 3420,
        "substitutions_requested": 1890,
        "chat_messages": 5670,
        "average_user_satisfaction": 4.5
    }
}
```

**Metric Collection**:

```python
from prometheus_client import Counter, Histogram, Gauge

# Define metrics
request_count = Counter(
    'ai_requests_total',
    'Total AI requests',
    ['version', 'operation']
)

request_latency = Histogram(
    'ai_request_latency_seconds',
    'AI request latency',
    ['version', 'operation']
)

active_users = Gauge(
    'active_users',
    'Number of active users'
)

# Use in code
@app.post("/api/v1/ai/diet-plan")
async def generate_diet_plan(...):
    start_time = time.time()
    
    try:
        result = await ai_service.generate_diet_plan(...)
        request_count.labels(version='v2', operation='diet_plan').inc()
        return result
    finally:
        latency = time.time() - start_time
        request_latency.labels(version='v2', operation='diet_plan').observe(latency)
```

#### 2. Logs (What happened in detail?)

**Structured Logging**:

```python
import logging
import json

logger = logging.getLogger("ai_operations")

# Instead of:
logger.info(f"User {user_id} generated diet plan")

# Use structured logging:
logger.info(json.dumps({
    "event": "diet_plan_generated",
    "user_id": user_id,
    "ai_version": "v2",
    "latency_ms": 1250,
    "success": True,
    "timestamp": datetime.utcnow().isoformat()
}))
```

**Log Levels**:
- **DEBUG**: Detailed diagnostic info
- **INFO**: General operational events
- **WARNING**: Something unexpected but handled
- **ERROR**: Error occurred, needs attention
- **CRITICAL**: System failure, immediate action required

**Example Logs**:

```json
// INFO: Successful operation
{
  "level": "INFO",
  "timestamp": "2026-01-01T10:30:00Z",
  "event": "diet_plan_generated",
  "user_id": "user_12345",
  "ai_version": "v2",
  "operation": "generate_diet_plan",
  "latency_ms": 1250,
  "success": true
}

// ERROR: Operation failed
{
  "level": "ERROR",
  "timestamp": "2026-01-01T10:35:00Z",
  "event": "diet_plan_failed",
  "user_id": "user_67890",
  "ai_version": "v2",
  "operation": "generate_diet_plan",
  "error": "DatabaseConnectionError",
  "stack_trace": "...",
  "retry_count": 3
}
```

#### 3. Traces (How did requests flow through system?)

**Distributed Tracing**:

```python
from opentelemetry import trace

tracer = trace.get_tracer(__name__)

@router.post("/api/v1/ai/diet-plan")
async def generate_diet_plan(...):
    with tracer.start_as_current_span("generate_diet_plan") as span:
        span.set_attribute("user_id", user.id)
        span.set_attribute("ai_version", "v2")
        
        # Nested span for database query
        with tracer.start_as_current_span("query_foods_db"):
            foods = await foods_collection.find(...).to_list(100)
        
        # Nested span for AI processing
        with tracer.start_as_current_span("ai_processing"):
            result = await ai_service.generate_diet_plan(...)
        
        span.set_attribute("foods_count", len(foods))
        return result
```

### Dashboards

#### Grafana Dashboard Example

```json
{
  "dashboard": {
    "title": "AI Diet Planner - Production Metrics",
    "panels": [
      {
        "title": "Requests per Second",
        "targets": [
          {
            "expr": "rate(ai_requests_total[5m])"
          }
        ]
      },
      {
        "title": "Latency (p95)",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, ai_request_latency_seconds)"
          }
        ]
      },
      {
        "title": "Error Rate by Version",
        "targets": [
          {
            "expr": "rate(ai_errors_total[5m]) / rate(ai_requests_total[5m])"
          }
        ]
      },
      {
        "title": "User Satisfaction Score",
        "targets": [
          {
            "expr": "avg(user_feedback_rating)"
          }
        ]
      }
    ]
  }
}
```

---

## 🔧 Continuous Integration/Deployment

### CI Pipeline (GitHub Actions)

```yaml
# .github/workflows/ci.yml

name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install -r backend/requirements.txt
          pip install pytest pytest-cov pytest-asyncio
      
      - name: Run tests
        run: |
          cd backend
          pytest tests/ --cov=ai_services --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          file: ./backend/coverage.xml

  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Lint with flake8
        run: |
          pip install flake8
          flake8 backend/ --max-line-length=120
      
      - name: Type checking with mypy
        run: |
          pip install mypy
          mypy backend/ai_services/

  build:
    needs: [test, lint]
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v3
      
      - name: Build Docker image
        run: |
          docker build -t diet-planner:${{ github.sha }} ./backend
      
      - name: Push to registry
        run: |
          echo ${{ secrets.DOCKER_PASSWORD }} | docker login -u ${{ secrets.DOCKER_USERNAME }} --password-stdin
          docker tag diet-planner:${{ github.sha }} yourregistry/diet-planner:latest
          docker push yourregistry/diet-planner:latest

  deploy:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to production
        run: |
          # Deploy to Kubernetes
          kubectl set image deployment/backend backend=yourregistry/diet-planner:${{ github.sha }}
          kubectl rollout status deployment/backend
```

### CD Deployment Strategies

#### 1. Blue-Green Deployment

```bash
# Deploy V2 (green) alongside V1 (blue)
kubectl apply -f k8s/backend-v2-deployment.yaml

# Test V2
curl https://api-v2.dietplanner.com/health

# Switch traffic to V2
kubectl patch service backend-service -p '{"spec":{"selector":{"version":"v2"}}}'

# If issues, rollback instantly
kubectl patch service backend-service -p '{"spec":{"selector":{"version":"v1"}}}'
```

#### 2. Canary Deployment

```yaml
# Istio VirtualService for canary
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: backend-canary
spec:
  hosts:
  - api.dietplanner.com
  http:
  - match:
    - headers:
        canary:
          exact: "true"
    route:
    - destination:
        host: backend-v2
  - route:
    - destination:
        host: backend-v1
      weight: 95
    - destination:
        host: backend-v2
      weight: 5
```

---

## ✅ Production Best Practices

### 1. Error Handling

```python
from functools import wraps
from fastapi import HTTPException

class AIServiceError(Exception):
    """Base exception for AI service errors"""
    pass

class DatabaseError(AIServiceError):
    """Database operation failed"""
    pass

class AIProcessingError(AIServiceError):
    """AI processing failed"""
    pass

def handle_ai_errors(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except DatabaseError as e:
            logger.error(f"Database error: {e}")
            raise HTTPException(
                status_code=503,
                detail="Service temporarily unavailable. Please try again."
            )
        except AIProcessingError as e:
            logger.error(f"AI processing error: {e}")
            raise HTTPException(
                status_code=500,
                detail="Failed to process request. Our team has been notified."
            )
        except Exception as e:
            logger.critical(f"Unexpected error: {e}", exc_info=True)
            # Alert on-call engineer
            alert_team(str(e))
            raise HTTPException(
                status_code=500,
                detail="An unexpected error occurred."
            )
    return wrapper

@router.post("/api/v1/ai/diet-plan")
@handle_ai_errors
async def generate_diet_plan(...):
    # Your code here
    pass
```

### 2. Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/v1/ai/diet-plan")
@limiter.limit("10/minute")  # Max 10 requests per minute per user
async def generate_diet_plan(request: Request, ...):
    # Your code
    pass
```

### 3. Caching

```python
from redis import asyncio as aioredis
import json

redis = aioredis.from_url("redis://localhost")

async def get_cached_or_generate(cache_key: str, generator_func, ttl: int = 3600):
    """Get from cache or generate and cache"""
    
    # Try cache first
    cached = await redis.get(cache_key)
    if cached:
        return json.loads(cached)
    
    # Generate if not cached
    result = await generator_func()
    
    # Cache the result
    await redis.setex(cache_key, ttl, json.dumps(result))
    
    return result

@router.get("/api/v1/ai/popular-foods")
async def get_popular_foods():
    return await get_cached_or_generate(
        cache_key="popular_foods:v1",
        generator_func=lambda: query_popular_foods_from_db(),
        ttl=86400  # 24 hours
    )
```

### 4. Health Checks

```python
@router.get("/health")
async def health_check():
    """Comprehensive health check"""
    
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "checks": {}
    }
    
    # Check database
    try:
        await db.command("ping")
        health_status["checks"]["database"] = "healthy"
    except Exception as e:
        health_status["checks"]["database"] = f"unhealthy: {e}"
        health_status["status"] = "degraded"
    
    # Check AI service
    try:
        ai_service = AIServiceFactory.get_service()
        health_status["checks"]["ai_service"] = f"healthy (version: {ai_service.version})"
    except Exception as e:
        health_status["checks"]["ai_service"] = f"unhealthy: {e}"
        health_status["status"] = "unhealthy"
    
    # Check external APIs
    try:
        response = await check_gemini_api()
        health_status["checks"]["gemini_api"] = "healthy"
    except Exception:
        health_status["checks"]["gemini_api"] = "degraded (fallback available)"
    
    status_code = 200 if health_status["status"] != "unhealthy" else 503
    return JSONResponse(content=health_status, status_code=status_code)
```

---

## 🚨 Incident Response

### Incident Severity Levels

| Level | Description | Response Time | Example |
|-------|-------------|---------------|---------|
| P0 | Complete outage | < 15 min | API down |
| P1 | Major degradation | < 30 min | Error rate > 10% |
| P2 | Minor issue | < 2 hours | Slow response times |
| P3 | Non-critical | Next business day | Typo in logs |

### Runbook Example

#### Problem: High Error Rate

**Symptoms**:
- Error rate > 5%
- User complaints
- Alert triggered

**Investigation**:
1. Check metrics dashboard
2. Review recent logs
3. Compare to previous deployments
4. Check external dependencies

**Resolution**:
```bash
# 1. Identify version causing issues
kubectl get pods -l app=backend

# 2. Check logs
kubectl logs -l app=backend,version=v2 --tail=100

# 3. If V2 is problematic, rollback
kubectl rollout undo deployment/backend

# 4. Verify error rate decreased
# Check Grafana dashboard

# 5. Post-mortem
# Document issue, root cause, prevention
```

---

## 📈 Continuous Improvement

### Feedback → Improvement Loop

```mermaid
graph LR
    A[Collect Feedback] --> B[Analyze Patterns]
    B --> C[Identify Issues]
    C --> D[Prioritize Fixes]
    D --> E[Implement Changes]
    E --> F[Test in Staging]
    F --> G[Deploy to Production]
    G --> H[Monitor Impact]
    H --> A
```

### Quarterly ML/AI Review

**Agenda**:
1. Review user feedback ratings
2. Analyze error patterns
3. Compare AI version performance
4. Identify improvement opportunities
5. Plan next version features

**Example Report**:
```
Q1 2026 AI Performance Review

Metrics:
- V2 adoption: 85% of users
- Average satisfaction: 4.5/5
- Error rate: 0.4% (target: <1%)
- P95 latency: 1.45s (target: <2s)

Insights:
- Users love meal variety feature
- Substitution accuracy needs improvement
- Chat responses sometimes generic

Action Items:
- V2.2: Improve substitution algorithm
- V2.3: Add conversational memory to chat
- V3.0: Integrate real ML model for recommendations
```

---

## 🎯 Summary

This MLOps approach provides:

✅ **Version Control**: Track AI logic changes  
✅ **Observability**: Full visibility into system behavior  
✅ **Reliability**: Health checks, error handling, rollbacks  
✅ **Scalability**: Metrics-driven auto-scaling  
✅ **Continuous Improvement**: Feedback loops and iteration  

**Result**: Production-ready system that can be maintained, improved, and scaled! 🚀
