# System Architecture Diagrams

## 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                             │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   Desktop    │  │   Web App    │  │  Mobile App  │         │
│  │  (Electron)  │  │   (React)    │  │ (React Native)│         │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘         │
│         │                  │                  │                  │
│         └──────────────────┼──────────────────┘                  │
│                            │                                     │
│                    HTTPS + JWT Auth                             │
└────────────────────────────┼─────────────────────────────────────┘
                             │
┌────────────────────────────┼─────────────────────────────────────┐
│                     API GATEWAY / LOAD BALANCER                  │
└────────────────────────────┼─────────────────────────────────────┘
                             │
┌────────────────────────────┼─────────────────────────────────────┐
│                        BACKEND LAYER                             │
├─────────────────────────────────────────────────────────────────┤
│  ┌───────────────────────────────────────────────────┐          │
│  │            FastAPI Application                    │          │
│  │  ┌─────────────────────────────────────────┐     │          │
│  │  │  Authentication & Authorization          │     │          │
│  │  │  (JWT, User Management)                  │     │          │
│  │  └─────────────────────────────────────────┘     │          │
│  │  ┌─────────────────────────────────────────┐     │          │
│  │  │  Legacy Routes                           │     │          │
│  │  │  - /auth/*                               │     │          │
│  │  │  - /user/*                               │     │          │
│  │  │  - /diet/*                               │     │          │
│  │  │  - /chat/*                               │     │          │
│  │  └─────────────────────────────────────────┘     │          │
│  │  ┌─────────────────────────────────────────┐     │          │
│  │  │  🆕 AI Services API                     │     │          │
│  │  │  - POST /api/v1/ai/diet-plan            │     │          │
│  │  │  - POST /api/v1/ai/substitutions        │     │          │
│  │  │  - POST /api/v1/ai/progress             │     │          │
│  │  │  - POST /api/v1/ai/chat                 │     │          │
│  │  │  - POST /api/v1/ai/feedback             │     │          │
│  │  │  - GET  /api/v1/ai/metrics              │     │          │
│  │  └─────────────────────────────────────────┘     │          │
│  └───────────────────────┬───────────────────────────┘          │
│                          │                                       │
│  ┌───────────────────────▼───────────────────────────┐          │
│  │         🆕 AI Service Factory                     │          │
│  │         (Version Management)                      │          │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐          │          │
│  │  │   V1    │  │   V2    │  │   V3    │          │          │
│  │  │ Rule-   │  │Context- │  │ML Model │          │          │
│  │  │ Based   │  │ Aware   │  │ Based   │          │          │
│  │  └─────────┘  └─────────┘  └─────────┘          │          │
│  └───────────────────────┬───────────────────────────┘          │
│                          │                                       │
│  ┌───────────────────────▼───────────────────────────┐          │
│  │         🆕 MLOps Monitoring Layer                 │          │
│  │  - Structured Logging                             │          │
│  │  - Performance Metrics                            │          │
│  │  - Feedback Collection                            │          │
│  │  - Error Tracking                                 │          │
│  └───────────────────────────────────────────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                             │
┌────────────────────────────┼─────────────────────────────────────┐
│                      DATA LAYER                                  │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   MongoDB    │  │    Redis     │  │  Prometheus  │          │
│  │  (Primary)   │  │  (Caching)   │  │  (Metrics)   │          │
│  │              │  │              │  │              │          │
│  │ - Users      │  │ - Food cache │  │ - Latency    │          │
│  │ - Foods      │  │ - Plans      │  │ - Errors     │          │
│  │ - Meal Plans │  │ - Sessions   │  │ - Volume     │          │
│  │ - Feedback   │  │              │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Request Flow - Generate Diet Plan

```
User (Desktop App)
  │
  │ 1. Click "Generate Plan"
  │
  ▼
┌─────────────────────┐
│  Desktop App (UI)   │
│  - Collect preferences
│  - Prepare request
└──────────┬──────────┘
           │
           │ 2. POST /api/v1/ai/diet-plan
           │    Authorization: Bearer <JWT>
           │    {"preferences": {...}, "ai_version": "v2"}
           │
           ▼
┌─────────────────────┐
│   Backend API       │
│  - Verify JWT       │────────────┐
│  - Extract user     │            │ 3. Get user from DB
└──────────┬──────────┘            │
           │                       ▼
           │                  ┌─────────┐
           │                  │ MongoDB │
           │                  └─────────┘
           │
           │ 4. Get AI Service
           ▼
┌─────────────────────┐
│ AI Service Factory  │
│  - Check version    │
│  - Return V2 service│
└──────────┬──────────┘
           │
           │ 5. Generate plan
           ▼
┌─────────────────────┐
│ DietAIServiceV2     │
│  - Calculate BMR    │
│  - Set macros       │
│  - Query foods      │────────────┐
│  - Ensure variety   │            │ 6. Get foods
│  - Build weekly plan│            │
└──────────┬──────────┘            ▼
           │                  ┌─────────┐
           │                  │ MongoDB │
           │                  └─────────┘
           │
           │ 7. Log & Monitor
           ▼
┌─────────────────────┐
│  MLOps Monitoring   │
│  - Log operation    │────────────┐
│  - Record latency   │            │ 8. Store logs
│  - Track metrics    │            │
└──────────┬──────────┘            ▼
           │                  ┌──────────┐
           │                  │ Log File │
           │                  └──────────┘
           │
           │ 9. Return plan
           ▼
┌─────────────────────┐
│   Backend API       │
│  - Format response  │
│  - Send JSON        │
└──────────┬──────────┘
           │
           │ 10. Display result
           ▼
┌─────────────────────┐
│  Desktop App (UI)   │
│  - Parse response   │
│  - Render meal plan │
│  - Show insights    │
└─────────────────────┘
```

---

## 🧩 AI Service Layer Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   AI Service Layer                       │
└─────────────────────────────────────────────────────────┘
                            │
                ┌───────────┼───────────┐
                │           │           │
        ┌───────▼───────┐   │   ┌──────▼──────┐
        │  BaseAIService│◄──┼──►│  Factory    │
        │  (Abstract)   │   │   │  Pattern    │
        │               │   │   │             │
        │ Methods:      │   │   │ get_service │
        │ - diet_plan   │   │   │ (version)   │
        │ - substitution│   │   └─────────────┘
        │ - progress    │   │
        │ - chat        │   │
        └───────┬───────┘   │
                │           │
       ┌────────┼───────────┼────────┐
       │        │           │        │
   ┌───▼────┐ ┌▼─────┐ ┌───▼────┐ ┌▼──────┐
   │   V1   │ │  V2  │ │   V3   │ │ Future│
   │Rule-   │ │Context│ │ML Model│ │Version│
   │Based   │ │Aware │ │Based   │ │  s    │
   └────────┘ └──────┘ └────────┘ └───────┘
```

**Benefits**:
- Easy to add new versions
- A/B testing different implementations
- Gradual rollout of improvements
- No breaking changes to API

---

## 📊 MLOps Monitoring Flow

```
┌─────────────────────────────────────────────────────────┐
│                  Every AI Request                        │
└─────────────────────┬───────────────────────────────────┘
                      │
          ┌───────────┼───────────┐
          │           │           │
      ┌───▼───┐   ┌───▼───┐   ┌──▼────┐
      │ Logger│   │Metrics│   │Monitor│
      │       │   │       │   │       │
      │ JSON  │   │Counter│   │Latency│
      │ Logs  │   │Gauge  │   │Traces │
      └───┬───┘   └───┬───┘   └───┬───┘
          │           │           │
          │           │           │
      ┌───▼───────────▼───────────▼───┐
      │                                │
      │     Observability Platform     │
      │                                │
      │  ┌──────────┐  ┌───────────┐  │
      │  │ Log File │  │Prometheus │  │
      │  └────┬─────┘  └─────┬─────┘  │
      │       │              │         │
      │  ┌────▼──────────────▼─────┐  │
      │  │      Grafana             │  │
      │  │   (Visualization)        │  │
      │  └─────────┬────────────────┘  │
      └────────────┼────────────────────┘
                   │
         ┌─────────▼─────────┐
         │  Engineer/Team    │
         │  - Debug issues   │
         │  - Monitor health │
         │  - Improve AI     │
         └───────────────────┘
```

---

## 🔐 Authentication & Authorization Flow

```
┌──────────────┐
│  User Login  │
└──────┬───────┘
       │
       │ 1. POST /auth/login
       │    {email, password}
       │
       ▼
┌──────────────────────┐
│  Backend API         │
│  - Find user         │──────┐
│  - Verify password   │      │
└──────┬───────────────┘      │
       │                      │
       │                      ▼
       │                 ┌─────────┐
       │                 │ MongoDB │
       │                 │ (Users) │
       │                 └─────────┘
       │
       │ 2. Generate JWT
       │
       ▼
┌──────────────────────┐
│  JWT Handler         │
│  - Create token      │
│  - Include user_id   │
│  - Set expiration    │
└──────┬───────────────┘
       │
       │ 3. Return token
       │    {access_token, user_info}
       │
       ▼
┌──────────────────────┐
│  Desktop App         │
│  - Store token       │
│  - Save in secure    │
│    local storage     │
└──────┬───────────────┘
       │
       │ For subsequent requests:
       │
       │ 4. Include token
       │    Authorization: Bearer <TOKEN>
       │
       ▼
┌──────────────────────┐
│  Backend API         │
│  - Verify JWT        │
│  - Extract user_id   │
│  - Get user profile  │
└──────┬───────────────┘
       │
       │ 5. Process request
       │    with user context
       │
       ▼
┌──────────────────────┐
│  AI Services         │
│  - Personalized      │
│    recommendations   │
└──────────────────────┘
```

---

## 🚀 Deployment Architecture (Kubernetes)

```
┌─────────────────────────────────────────────────────────┐
│                     Internet                             │
└─────────────────────┬───────────────────────────────────┘
                      │
                      │ HTTPS
                      │
┌─────────────────────▼───────────────────────────────────┐
│                  Ingress (NGINX)                         │
│               Load Balancer + TLS                        │
└─────────────────────┬───────────────────────────────────┘
                      │
           ┌──────────┴──────────┐
           │                     │
┌──────────▼──────────┐  ┌──────▼──────────┐
│   Backend Service   │  │ Frontend CDN    │
│   (ClusterIP)       │  │ (Vercel/Netlify)│
└──────────┬──────────┘  └─────────────────┘
           │
    ┌──────┴──────┬──────┬──────┐
    │             │      │      │
┌───▼───┐  ┌──────▼─┐ ┌─▼────┐ ┌▼─────┐
│Pod 1  │  │ Pod 2  │ │Pod 3 │ │Pod N │
│       │  │        │ │      │ │      │
│Backend│  │Backend │ │Backend│ │Backend│
│+ V2 AI│  │+ V2 AI │ │+ V2 AI│ │+ V2 AI│
└───┬───┘  └────┬───┘ └──┬───┘ └┬─────┘
    │           │         │      │
    └───────────┴─────────┴──────┘
                │
    ┌───────────┴───────────┐
    │                       │
┌───▼──────┐        ┌───────▼──────┐
│ MongoDB  │        │    Redis     │
│ Cluster  │        │   (Cache)    │
│          │        │              │
│ Primary  │        │ - Sessions   │
│ + 2      │        │ - Food data  │
│ Replicas │        │              │
└──────────┘        └──────────────┘

┌─────────────────────────────────────┐
│      Monitoring Stack               │
│  ┌────────────┐  ┌──────────────┐  │
│  │ Prometheus │  │   Grafana    │  │
│  │  (Metrics) │──│ (Dashboards) │  │
│  └────────────┘  └──────────────┘  │
└─────────────────────────────────────┘
```

**Scaling**:
- Horizontal Pod Autoscaler (HPA): 2-10 pods
- Trigger: CPU > 70% or Memory > 80%
- Scale up: Add pod in ~30 seconds
- Scale down: Remove pod after 5 min cooldown

---

## 🔄 A/B Testing Architecture

```
┌──────────────┐
│  User Request│
└──────┬───────┘
       │
       ▼
┌──────────────────┐
│  Load Balancer   │
│  or Gateway      │
└──────┬───────────┘
       │
       │ Route based on:
       │ - User ID hash
       │ - Feature flag
       │ - Random %
       │
   ┌───┴────┐
   │        │
┌──▼──┐  ┌─▼───┐
│ V2  │  │ V3  │
│ 80% │  │ 20% │  ◄── Canary deployment
└──┬──┘  └─┬───┘
   │        │
   └────┬───┘
        │
        ▼
┌──────────────────┐
│   Monitoring     │
│  - Compare V2 vs V3
│  - Latency       │
│  - Error rate    │
│  - User feedback │
└──────────────────┘
        │
        ▼
    ┌───────┐
    │ Winner│  ◄── Promote to 100%
    └───────┘
```

---

## 📈 Future Architecture (ML Integration)

```
┌──────────────────────────────────────────────────┐
│              Training Pipeline                    │
├──────────────────────────────────────────────────┤
│  User Feedback                                   │
│       │                                          │
│       ▼                                          │
│  ┌─────────────────────────────────┐            │
│  │  Data Collection & Preparation  │            │
│  │  - User interactions            │            │
│  │  - Feedback ratings             │            │
│  │  - Success metrics              │            │
│  └────────────┬────────────────────┘            │
│               │                                  │
│               ▼                                  │
│  ┌─────────────────────────────────┐            │
│  │  Model Training (offline)       │            │
│  │  - PyTorch/TensorFlow           │            │
│  │  - Feature engineering          │            │
│  │  - Hyperparameter tuning        │            │
│  └────────────┬────────────────────┘            │
│               │                                  │
│               ▼                                  │
│  ┌─────────────────────────────────┐            │
│  │  Model Validation & Testing     │            │
│  │  - A/B test against V2          │            │
│  │  - Performance metrics          │            │
│  └────────────┬────────────────────┘            │
│               │                                  │
│               ▼                                  │
│  ┌─────────────────────────────────┐            │
│  │  Model Registry (MLflow)        │            │
│  │  - Version control              │            │
│  │  - Metadata                     │            │
│  └────────────┬────────────────────┘            │
└───────────────┼──────────────────────────────────┘
                │
                │ Deploy new version
                │
                ▼
┌──────────────────────────────────────────────────┐
│         Production (Inference)                    │
├──────────────────────────────────────────────────┤
│  ┌─────────────────────────────────┐            │
│  │  DietAIServiceV3 (ML-based)     │            │
│  │  - Load model from registry     │            │
│  │  - Real-time predictions        │            │
│  │  - Fallback to V2 on errors     │            │
│  └─────────────────────────────────┘            │
└──────────────────────────────────────────────────┘
```

---

## 🎯 Summary

This architecture provides:

✅ **Scalability** - Horizontal scaling with Kubernetes  
✅ **Reliability** - Health checks, auto-recovery, fallbacks  
✅ **Observability** - Full logging, metrics, tracing  
✅ **Maintainability** - Clean interfaces, version control  
✅ **Flexibility** - Easy to add features, swap implementations  

**Ready for production at scale! 🚀**
