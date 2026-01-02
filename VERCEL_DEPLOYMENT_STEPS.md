# 🚀 Vercel Deployment - Quick Guide

## ⚡ Quick Summary

**Frontend (React)** → Vercel ✅  
**Backend (FastAPI Python)** → Railway/Render (Vercel doesn't support Python backends well)

---

## 📋 Step-by-Step Deployment

### **Step 1: Backend Deployment (Railway - Recommended)**

#### Option A: Using Railway CLI
```bash
# Install Railway CLI
npm i -g @railway/cli

# Login
railway login

# Initialize project
cd "D:/workspace/diet planner/Ai_Diet_Planner-main/backend"
railway init

# Add environment variables
railway variables set MONGO_URI="your_mongodb_uri"
railway variables set JWT_SECRET="your_secret_key_here"
railway variables set GEMINI_API_KEY="AIzaSyCsz93ArbtNgQV1KexfQ09eDiTXcKEpkoY"
railway variables set GEMINI_MODEL="gemini-flash-lite-latest"

# Deploy
railway up
```

#### Option B: Using Railway Dashboard
1. Go to https://railway.app
2. Click "New Project" → "Deploy from GitHub"
3. Connect your GitHub account
4. Select your repo: `Ai_Diet_Planner`
5. Railway will auto-detect `backend/` folder
6. Add environment variables in Settings:
   - `MONGO_URI` = `mongodb+srv://user:pass@cluster.mongodb.net/diet_planner`
   - `JWT_SECRET` = `your-secret-key-here`
   - `GEMINI_API_KEY` = `AIzaSyCsz93ArbtNgQV1KexfQ09eDiTXcKEpkoY`
   - `GEMINI_MODEL` = `gemini-flash-lite-latest`
7. Click "Deploy"
8. Copy the public URL: `https://your-project.up.railway.app`

---

### **Step 2: Frontend Deployment (Vercel)**

#### Option A: Using Vercel CLI
```bash
# Install Vercel CLI
npm i -g vercel

# Login
vercel login

# Deploy from frontend folder
cd "D:/workspace/diet planner/Ai_Diet_Planner-main/frontend"
vercel

# Follow prompts:
# - Set up and deploy? Yes
# - Which scope? Your account
# - Link to existing project? No
# - Project name? ai-diet-planner
# - Directory? ./
# - Override settings? No

# Add environment variable
vercel env add VITE_API_BASE_URL production
# Enter: https://your-backend.up.railway.app

# Deploy to production
vercel --prod
```

#### Option B: Using Vercel Dashboard
1. Go to https://vercel.com
2. Click "Add New" → "Project"
3. Import from GitHub:
   - Select repository: `Ai_Diet_Planner`
   - Root Directory: `frontend` ← **Important!**
   - Framework Preset: Vite (auto-detected)
4. Configure:
   - Build Command: `npm run build`
   - Output Directory: `dist`
   - Install Command: `npm install`
5. Add Environment Variable:
   - Key: `VITE_API_BASE_URL`
   - Value: `https://your-backend.up.railway.app` (from Step 1)
6. Click "Deploy"
7. Wait 2-3 minutes
8. Your app is live! 🎉

---

### **Step 3: Setup MongoDB Atlas (Free)**

1. Go to https://www.mongodb.com/cloud/atlas
2. Create free account
3. Build a Database → M0 Free
4. Create Database User:
   - Username: `admin`
   - Password: `YourStrongPassword123`
5. Network Access → Add IP Address → `0.0.0.0/0` (Allow from anywhere)
6. Connect → Drivers → Copy connection string:
   ```
   mongodb+srv://admin:YourStrongPassword123@cluster0.mongodb.net/diet_planner?retryWrites=true&w=majority
   ```
7. Update in Railway environment variables

---

### **Step 4: Seed Database**

After backend is deployed:

```bash
# Using Railway CLI
railway run python seed_large_db.py

# OR using Railway Dashboard → Shell
# Navigate to project → Shell → Run:
python seed_large_db.py
```

This will insert 694 food items.

---

## 🔧 Configuration Files Already Set

### ✅ `frontend/vercel.json`
```json
{
  "version": 2,
  "framework": "vite",
  "buildCommand": "npm run build",
  "outputDirectory": "dist"
}
```

### ✅ `backend/railway.toml` (if using Railway)
Already configured for automatic deployment.

---

## 🌐 Expected URLs

After deployment:
- **Frontend:** `https://ai-diet-planner.vercel.app`
- **Backend:** `https://your-project.up.railway.app`
- **API Docs:** `https://your-project.up.railway.app/docs`
- **Metrics:** `https://your-project.up.railway.app/metrics`

---

## ✅ Verification Checklist

### Backend Health Check
```bash
curl https://your-backend.up.railway.app/
# Should return: {"status":"ok","message":"Smart AI Diet Planner API - Enhanced with MLOps"}
```

### API Docs
Visit: `https://your-backend.up.railway.app/docs`

### Prometheus Metrics
Visit: `https://your-backend.up.railway.app/metrics`

### Frontend
Visit: `https://ai-diet-planner.vercel.app`

---

## 🐛 Troubleshooting

### Issue: Backend 500 Error
**Solution:** Check Railway logs
```bash
railway logs
```
Common fixes:
- Missing environment variables
- MongoDB connection failed
- Gemini API key invalid

### Issue: Frontend "Cannot connect to backend"
**Solution:** Update `VITE_API_BASE_URL`
```bash
# In Vercel Dashboard
vercel env add VITE_API_BASE_URL production
# Enter correct Railway backend URL
vercel --prod
```

### Issue: CORS Error
**Solution:** Backend already configured for CORS in `main.py`:
```python
allow_origins=[
    "https://aidietplanner.vercel.app",
    "https://aidietplanner-*.vercel.app",
]
```
Add your Vercel URL if different.

---

## 💰 Cost Estimate

- **MongoDB Atlas:** Free (512 MB)
- **Railway Backend:** $5/month (500 hours free)
- **Vercel Frontend:** Free (100 GB bandwidth)
- **Gemini API:** Free (15 requests/min)

**Total:** ~$0-5/month

---

## 🔄 Auto-Deploy Setup

### GitHub → Vercel (Automatic)
Already configured! Every push to `main` auto-deploys.

### GitHub → Railway (Automatic)
1. Railway Dashboard → Settings
2. Connect GitHub repo
3. Enable "Auto-deploy on push"
4. Set branch: `main`

---

## 📱 Custom Domain (Optional)

### Vercel
1. Go to Project Settings → Domains
2. Add domain: `yourdomain.com`
3. Add DNS records as shown
4. SSL auto-configured

### Railway
1. Settings → Domains
2. Click "Generate Domain" or add custom

---

## 🎯 Next Steps

1. ✅ Deploy Backend to Railway
2. ✅ Get Backend URL
3. ✅ Deploy Frontend to Vercel with Backend URL
4. ✅ Seed Database
5. ✅ Test Registration/Login
6. ✅ Test Diet Plan Generation
7. ✅ Test Chatbot

---

## 📞 Need Help?

Common commands:
```bash
# Railway logs
railway logs

# Vercel logs  
vercel logs

# Redeploy
railway up        # Backend
vercel --prod     # Frontend
```

---

**Ready to Deploy?** 

Choose your preferred method:
- **Fastest:** Vercel Dashboard (Option B) for frontend + Railway Dashboard for backend
- **CLI:** Use commands above for full control

Let me know if you need help with any step! 🚀
