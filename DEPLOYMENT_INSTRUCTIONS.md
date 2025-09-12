# 🚀 Deploying Smart Attendance System to Render.com

## Prerequisites
1. A Render.com account
2. Your project code hosted on GitHub
3. Firebase configuration set up

## Deployment Steps

### 1. Push Your Code to GitHub
First, make sure your code is on GitHub:
```bash
cd /Users/pruthviraj/smart-attendance
git init
git add .
git commit -m "Initial commit for deployment"
git branch -M main
git remote add origin https://github.com/your-username/smart-attendance-system.git
git push -u origin main
```

### 2. Deploy to Render.com
1. Go to https://render.com/
2. Sign in or create an account
3. Click "New +" and select "Web Service"
4. Connect your GitHub account when prompted
5. Select your smart-attendance-system repository
6. Fill in the following settings:
   - Name: smart-attendance-backend
   - Environment: Python 3
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
7. Click "Create Web Service"

### 3. Deploy Frontend to Render.com
1. Click "New +" and select "Static Site"
2. Select the same repository
3. Fill in the following settings:
   - Name: smart-attendance-frontend
   - Build Command: `npm install && npm run build`
   - Publish Directory: `dist`
4. Add environment variables:
   - Key: `VITE_API_URL`
   - Value: `https://your-backend-service.onrender.com` (URL of your deployed backend)
5. Click "Create Static Site"

### 4. Configure Firebase for Production
1. In Firebase Console, add your Render.com domain to authorized domains
2. Update your frontend Firebase configuration with the production keys

### 5. Set Up Environment Variables for Backend
In your Render.com backend service settings, add these environment variables:
- `FIREBASE_PROJECT_ID`: Your Firebase project ID
- `FIREBASE_PRIVATE_KEY`: Your Firebase private key
- `FIREBASE_CLIENT_EMAIL`: Your Firebase client email

## Post-Deployment Verification
1. Visit your frontend URL (e.g., https://smart-attendance-frontend.onrender.com)
2. Log in with admin credentials:
   - Email: pruthvirajpedgaonkar039@gmail.com
   - Password: Pruthviraj@123
3. Navigate to IoT Devices section to verify Pi connection features are working

## Important Notes
- First deployment may take 5-10 minutes
- Subsequent deployments will be faster
- Free tier may have some limitations on request frequency
- Make sure to update all API endpoints to use HTTPS in production