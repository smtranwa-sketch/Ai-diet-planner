# Run Locally Without Docker

Since Docker is not installed, you can run the backend directly with Python.

## Prerequisites

- Python 3.14 (✓ Already installed)
- MongoDB Atlas account (for cloud database) OR install MongoDB locally

## Option 1: Use MongoDB Atlas (Recommended - No Local Install)

1. **Create free MongoDB Atlas account**: https://www.mongodb.com/cloud/atlas/register
2. **Create a cluster** (free tier available)
3. **Get connection string**:
   - Click "Connect" on your cluster
   - Choose "Connect your application"
   - Copy the connection string (looks like: `mongodb+srv://username:password@cluster.mongodb.net/`)
4. **Update `.env` file**:
   ```env
   MONGODB_URI=your-atlas-connection-string-here
   JWT_SECRET=your-super-secret-jwt-key-change-this
   GEMINI_API_KEY=your-gemini-api-key-here
   ```

## Option 2: Install MongoDB Locally

1. Download from: https://www.mongodb.com/try/download/community
2. Install and start MongoDB service
3. Keep `.env` as is:
   ```env
   MONGODB_URI=mongodb://localhost:27017/diet_planner
   JWT_SECRET=your-super-secret-jwt-key-change-this
   GEMINI_API_KEY=your-gemini-api-key-here
   ```

## Run Backend

```bash
# Navigate to backend directory
cd "d:/workspace/diet planner/Ai_Diet_Planner-main/backend"

# Install dependencies (already running)
pip install -r requirements.txt

# Seed the database with food data
python seed_foods.py

# Start the server
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: **http://localhost:8000**
API documentation: **http://localhost:8000/docs**

## Run Frontend

```bash
# Navigate to frontend directory
cd "d:/workspace/diet planner/Ai_Diet_Planner-main/frontend"

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be available at: **http://localhost:5173**

## Test the AI Services

Once backend is running, test the new AI endpoints:

```bash
# Check health
curl http://localhost:8000/api/ai/health

# Get available AI versions
curl http://localhost:8000/api/ai/versions
```

## Project Features

The new architecture includes:
- ✅ Versioned AI services (V1: rule-based, V2: context-aware)
- ✅ MLOps monitoring and metrics
- ✅ Desktop-first API design
- ✅ Comprehensive logging
- ✅ Production-ready structure

See [ARCHITECTURE.md](ARCHITECTURE.md) for full details.
