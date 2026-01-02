# 🚀 Render Deployment - Complete Guide

## Step 1: MongoDB Atlas Setup (5 minutes)

### 1.1 Create Free MongoDB Cluster
1. Go to: https://www.mongodb.com/cloud/atlas/register
2. Sign up with Google/GitHub
3. Create Organization → Create Project
4. Build Database → **M0 Free** tier
5. Provider: **AWS**, Region: **N. Virginia (us-east-1)**
6. Cluster Name: `ai-diet-cluster`
7. Click **Create Deployment**

### 1.2 Create Database User
1. Username: `admin`
2. Password: **Generate** (save it!) or use: `DietPlanner2026!`
3. Click **Create Database User**

### 1.3 Add IP Whitelist
1. Click **Add IP Address**
2. Select: **Allow Access from Anywhere** (0.0.0.0/0)
3. Click **Add Entry**

### 1.4 Get Connection String
1. Click **Connect** → **Drivers**
2. Copy connection string:
```
mongodb+srv://admin:<password>@ai-diet-cluster.xxxxx.mongodb.net/?retryWrites=true&w=majority
```
3. Replace `<password>` with your actual password
4. Add database name at the end:
```
mongodb+srv://admin:DietPlanner2026!@ai-diet-cluster.xxxxx.mongodb.net/diet_planner?retryWrites=true&w=majority
```

**Save this URL!** ✅

---

## Step 2: Render Deployment (10 minutes)

### 2.1 Create Render Account
1. Go to: https://render.com/
2. Sign up with **GitHub**
3. Authorize Render to access repositories

### 2.2 Create New Web Service
1. Dashboard → **New +** → **Web Service**
2. Connect GitHub repository: `smtranwa-sketch/Ai-diet-planner`
3. Click **Connect**

### 2.3 Configure Service
**Name:** `ai-diet-planner-backend`
**Region:** Oregon (US West)
**Branch:** `main`
**Root Directory:** `backend`
**Runtime:** `Python 3`
**Build Command:**
```bash
pip install -r requirements.txt
```
**Start Command:**
```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

### 2.4 Add Environment Variables
Click **Advanced** → **Add Environment Variable**

| Key | Value |
|-----|-------|
| `MONGO_URI` | Your MongoDB Atlas connection string |
| `JWT_SECRET` | `your-super-secret-jwt-key-2026` |
| `GEMINI_API_KEY` | `AIzaSyCsz93ArbtNgQV1KexfQ09eDiTXcKEpkoY` |
| `GEMINI_MODEL` | `gemini-flash-lite-latest` |

**MongoDB URI Example:**
```
mongodb+srv://admin:DietPlanner2026!@ai-diet-cluster.xxxxx.mongodb.net/diet_planner?retryWrites=true&w=majority
```

### 2.5 Deploy
1. Click **Create Web Service**
2. Wait 5-10 minutes for build
3. Watch logs for errors

---

## Step 3: Seed Database (After Deployment)

### 3.1 Using Render Shell
1. Go to your service → **Shell** tab
2. Run commands:
```bash
cd backend
python seed_large_db.py
```

### 3.2 Verify Data
```bash
# Check if foods are seeded
python -c "from pymongo import MongoClient; import os; client = MongoClient(os.getenv('MONGO_URI')); print(client.get_database().foods.count_documents({}))"
```

Should show: **694**

---

## Step 4: Update Frontend with Backend URL

### 4.1 Get Backend URL
After Render deployment completes:
- URL will be: `https://ai-diet-planner-backend.onrender.com`
- Copy this URL

### 4.2 Update Vercel Environment Variable
```bash
cd '/d/workspace/diet planner/Ai_Diet_Planner-main/frontend'
vercel env add VITE_API_BASE_URL production
```
Enter: `https://ai-diet-planner-backend.onrender.com`

### 4.3 Redeploy Frontend
```bash
vercel --prod
```

---

## Step 5: Test Complete System

### 5.1 Test Backend
```bash
curl https://ai-diet-planner-backend.onrender.com/
```
Expected: `{"status":"ok","message":"Smart AI Diet Planner API - Enhanced with MLOps"}`

### 5.2 Test API Docs
Visit: `https://ai-diet-planner-backend.onrender.com/docs`

### 5.3 Test Metrics
Visit: `https://ai-diet-planner-backend.onrender.com/metrics`

### 5.4 Test Frontend
Visit: `https://frontend-pink-xi-51.vercel.app`
- Register new user
- Generate diet plan
- Test chatbot

---

## 🎯 Final URLs

- **Frontend:** https://frontend-pink-xi-51.vercel.app
- **Backend:** https://ai-diet-planner-backend.onrender.com
- **API Docs:** https://ai-diet-planner-backend.onrender.com/docs
- **Metrics:** https://ai-diet-planner-backend.onrender.com/metrics
- **GitHub:** https://github.com/smtranwa-sketch/Ai-diet-planner

---

## ⚠️ Important Notes

### Render Free Tier Limitations:
- **Cold starts:** 30-60 seconds after 15 minutes of inactivity
- **Sleep mode:** Service sleeps after inactivity
- **Solution:** Use cron-job.org to ping every 10 minutes

### Keep Render Service Awake:
1. Go to: https://cron-job.org/
2. Create job:
   - URL: `https://ai-diet-planner-backend.onrender.com/`
   - Interval: Every 10 minutes

---

## 🐛 Troubleshooting

### Build Failed?
Check Render logs for:
- Missing dependencies
- Python version mismatch
- Module import errors

**Solution:**
```bash
# Ensure requirements.txt has all dependencies
pip freeze > backend/requirements.txt
git add .
git commit -m "Update requirements.txt"
git push origin main
```

### Database Connection Failed?
- Verify MongoDB Atlas IP whitelist (0.0.0.0/0)
- Check connection string format
- Ensure database name is in URL
- Test connection locally first

### Frontend Can't Connect?
- Check CORS settings in backend main.py
- Verify VITE_API_BASE_URL in Vercel
- Check browser console for errors

---

## 📞 Quick Commands Reference

```bash
# Update frontend environment
vercel env add VITE_API_BASE_URL production
vercel --prod

# Check Render logs
# Go to: Render Dashboard → Service → Logs

# Seed database via Render Shell
python backend/seed_large_db.py

# Test backend locally
cd backend
uvicorn main:app --reload
```

---

Ready for deployment! Follow steps 1-5 in order. 🚀
