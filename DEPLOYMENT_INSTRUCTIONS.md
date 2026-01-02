# 🚀 Complete Deployment Instructions

## ✅ What's Already Done:
- ✅ Frontend deployed to Vercel: https://frontend-pink-xi-51.vercel.app
- ✅ Code pushed to GitHub: https://github.com/smtranwa-sketch/Ai-diet-planner
- ✅ Render configuration ready (render.yaml)

---

## 🎯 What You Need to Do (15 minutes total):

### **Step 1: Setup MongoDB Atlas (5 minutes)**

1. **Create Account:**
   - Visit: https://www.mongodb.com/cloud/atlas/register
   - Sign up with Google (fastest)

2. **Create Free Cluster:**
   - Click: **"Build a Database"**
   - Select: **M0 FREE**
   - Provider: **AWS**
   - Region: **N. Virginia (us-east-1)**
   - Cluster Name: `ai-diet-cluster`
   - Click: **"Create Deployment"**

3. **Create Database User:**
   - Username: `admin`
   - Password: Click **"Autogenerate Secure Password"** (SAVE THIS!)
   - Or use: `DietPlanner2026!`
   - Click: **"Create Database User"**

4. **Setup Network Access:**
   - Click: **"Network Access"** (left sidebar)
   - Click: **"Add IP Address"**
   - Choose: **"Allow Access from Anywhere"** (0.0.0.0/0)
   - Click: **"Confirm"**

5. **Get Connection String:**
   - Go to: **"Database"** → **"Connect"**
   - Choose: **"Connect your application"**
   - Copy the connection string:
   ```
   mongodb+srv://admin:<password>@ai-diet-cluster.xxxxx.mongodb.net/?retryWrites=true&w=majority
   ```
   - Replace `<password>` with your actual password
   - Add database name: `/diet_planner` before `?`
   
   **Final format:**
   ```
   mongodb+srv://admin:DietPlanner2026!@ai-diet-cluster.xxxxx.mongodb.net/diet_planner?retryWrites=true&w=majority
   ```
   
   **SAVE THIS CONNECTION STRING!** ✅

---

### **Step 2: Deploy Backend to Render (10 minutes)**

1. **Create Render Account:**
   - Visit: https://render.com/
   - Click: **"Get Started"**
   - Choose: **"Sign in with GitHub"**
   - Authorize Render

2. **Deploy from GitHub:**
   - Click: **"New +"** (top right)
   - Select: **"Web Service"**
   - Click: **"Connect account"** if needed
   - Find repository: `smtranwa-sketch/Ai-diet-planner`
   - Click: **"Connect"**

3. **Configure Service:**
   
   **Basic Settings:**
   - Name: `ai-diet-planner-backend`
   - Region: Oregon (US West)
   - Branch: `main`
   - Root Directory: `backend`
   - Runtime: `Python 3`
   
   **Build & Deploy:**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   
   **Instance Type:**
   - Select: **Free**

4. **Add Environment Variables:**
   
   Click: **"Advanced"** → **"Add Environment Variable"**
   
   Add these 4 variables:
   
   | Key | Value |
   |-----|-------|
   | `MONGO_URI` | `mongodb+srv://admin:DietPlanner2026!@ai-diet-cluster.xxxxx.mongodb.net/diet_planner?retryWrites=true&w=majority` |
   | `JWT_SECRET` | `ai-diet-planner-super-secret-jwt-key-2026` |
   | `GEMINI_API_KEY` | `AIzaSyCsz93ArbtNgQV1KexfQ09eDiTXcKEpkoY` |
   | `GEMINI_MODEL` | `gemini-flash-lite-latest` |
   
   **Note:** Use YOUR MongoDB connection string from Step 1!

5. **Deploy:**
   - Click: **"Create Web Service"**
   - Wait 5-10 minutes for build
   - Watch logs for "Application startup complete"
   
6. **Get Your Backend URL:**
   - Copy the URL: `https://ai-diet-planner-backend.onrender.com`
   - **SAVE THIS URL!** ✅

---

### **Step 3: Seed Database (5 minutes)**

After Render deployment completes:

1. **Open Render Shell:**
   - In Render dashboard → Your service
   - Click: **"Shell"** tab (top right)
   - Wait for shell to load

2. **Run Seed Command:**
   ```bash
   python seed_large_db.py
   ```
   
3. **Verify:**
   Should show:
   ```
   ✅ Inserted 694 food items!
   🥗 Vegetarian: 111 foods
   🍗 Non-Vegetarian: 200 foods
   🌱 Vegan: 383 foods
   ```

---

### **Step 4: Update Frontend with Backend URL (2 minutes)**

**Option A: Using Vercel Dashboard (Easiest)**
1. Go to: https://vercel.com/dashboard
2. Find project: `frontend`
3. Click: **"Settings"**
4. Click: **"Environment Variables"**
5. Find: `VITE_API_BASE_URL`
6. Click **"Edit"**
7. Change value to: `https://ai-diet-planner-backend.onrender.com`
8. Click: **"Save"**
9. Go to: **"Deployments"**
10. Click **"..."** on latest deployment → **"Redeploy"**

**Option B: Using CLI (if Vercel CLI installed)**
```bash
cd '/d/workspace/diet planner/Ai_Diet_Planner-main/frontend'
vercel env rm VITE_API_BASE_URL production
vercel env add VITE_API_BASE_URL production
# Enter: https://ai-diet-planner-backend.onrender.com
vercel --prod
```

---

## 🎉 Final Testing

### 1. Test Backend API:
```bash
curl https://ai-diet-planner-backend.onrender.com/
```
Expected: `{"status":"ok","message":"Smart AI Diet Planner API - Enhanced with MLOps"}`

### 2. Test API Docs:
Visit: https://ai-diet-planner-backend.onrender.com/docs

### 3. Test Prometheus Metrics:
Visit: https://ai-diet-planner-backend.onrender.com/metrics

### 4. Test Frontend:
1. Visit: https://frontend-pink-xi-51.vercel.app
2. Click: **"Register"**
3. Create account:
   - Email: test@example.com
   - Password: Test@123
   - Name: Test User
   - Age: 25, Height: 170, Weight: 70
   - Goal: Weight Loss
   - Diet: Vegetarian
4. Click: **"Generate Diet Plan"**
5. Should see 7-day meal plan
6. Test chatbot: Ask "Give me high protein breakfast ideas"

---

## 🔗 Your Complete Deployment URLs

After completion, you'll have:

- **Frontend:** https://frontend-pink-xi-51.vercel.app
- **Backend:** https://ai-diet-planner-backend.onrender.com
- **API Docs:** https://ai-diet-planner-backend.onrender.com/docs
- **Metrics:** https://ai-diet-planner-backend.onrender.com/metrics
- **GitHub:** https://github.com/smtranwa-sketch/Ai-diet-planner

---

## ⚠️ Important Notes

### Render Free Tier:
- **Cold Starts:** First request after 15 minutes takes 30-60 seconds
- **Automatic Sleep:** Service sleeps after inactivity
- **Solution:** Use UptimeRobot or cron-job.org to ping every 10 minutes

### Keep Service Awake:
1. Visit: https://uptimerobot.com/
2. Create free account
3. Add monitor:
   - Type: HTTP(s)
   - URL: https://ai-diet-planner-backend.onrender.com/
   - Interval: 5 minutes

---

## 🐛 Common Issues & Solutions

### ❌ "Build Failed" on Render
**Solution:** Check Render logs for missing dependencies
```bash
# If fails, check requirements.txt has all packages
```

### ❌ "Database Connection Failed"
**Solutions:**
1. Verify MongoDB Atlas IP whitelist includes 0.0.0.0/0
2. Check connection string has `/diet_planner` database name
3. Ensure password doesn't have special characters (use alphanumeric)

### ❌ Frontend shows "Cannot connect to server"
**Solutions:**
1. Check VITE_API_BASE_URL in Vercel settings
2. Verify CORS settings in backend (already configured)
3. Check browser console for actual error
4. Wait 60 seconds if Render service was sleeping

### ❌ "No food items in diet plan"
**Solution:** Run seed command again in Render Shell:
```bash
python seed_large_db.py
```

---

## 📞 Support

If you face any issues:
1. Check Render logs: Dashboard → Service → Logs
2. Check Vercel logs: Dashboard → Deployments → View Function Logs
3. Test backend directly with curl/Postman
4. Check MongoDB Atlas → Metrics to verify connection

---

## ✅ Checklist

- [ ] MongoDB Atlas cluster created
- [ ] Database user created with password
- [ ] IP whitelist configured (0.0.0.0/0)
- [ ] Connection string saved
- [ ] Render account created
- [ ] Backend deployed to Render
- [ ] Environment variables added (4 variables)
- [ ] Database seeded (694 foods)
- [ ] Frontend updated with backend URL
- [ ] Frontend redeployed
- [ ] Tested registration
- [ ] Tested diet plan generation
- [ ] Tested chatbot
- [ ] UptimeRobot monitor added (optional)

---

**Ready to go live! Follow steps 1-4 in order.** 🚀

**Total Time:** ~20 minutes
**Cost:** $0 (All free tiers)
