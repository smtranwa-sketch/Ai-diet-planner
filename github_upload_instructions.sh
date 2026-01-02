#!/bin/bash

# GitHub Upload Instructions
# ==========================

# Step 1: GitHub pe new repository create karo
echo "1. Go to: https://github.com/new"
echo "2. Repository name: ai-diet-planner-mlops"
echo "3. Description: AI-powered Diet Planner with MLOps, Gemini Chatbot, Prometheus Monitoring, 694 Foods Database"
echo "4. Public repository select karo"
echo "5. Click 'Create repository'"
echo ""

# Step 2: Remote add karo (replace USERNAME with your GitHub username)
echo "GitHub repository create karne ke baad, ye command run karo:"
echo ""
echo "cd '/d/workspace/diet planner/Ai_Diet_Planner-main'"
echo "git remote add origin https://github.com/smtranwa/ai-diet-planner-mlops.git"
echo "git push -u origin main"
echo ""

# Optional: If repository already exists and you want to force push
echo "Agar repository already exists, toh ye use karo:"
echo "git push -u origin main --force"
echo ""

# Step 3: Verify
echo "Upload verify karne ke liye:"
echo "https://github.com/smtranwa/ai-diet-planner-mlops"
