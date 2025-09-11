# 🚀 Step-by-Step Guide: Deploy to Render.com

## 📋 Prerequisites
1. GitHub account (you already have one: pruthviraj)
2. Internet connection
3. Web browser

## 🎯 What You'll Accomplish
- FREE 24/7 website hosting
- Auto-deployment when you push code
- SSL certificate (HTTPS)
- Global CDN

## 🛠️ STEP-BY-STEP INSTRUCTIONS

### STEP 1: Verify Your GitHub Repository
✅ Your repository is already created and configured:
- Repository URL: https://github.com/pruthviraj/smart-attendance-system
- All files are already pushed

### STEP 2: Create Render.com Account
1. Go to [https://render.com](https://render.com)
2. Click "Get Started"
3. Choose "Sign up with GitHub"
4. Authorize Render to access your GitHub account
5. Complete the registration process

### STEP 3: Deploy Your Application
1. After logging into Render, click the "Dashboard" link
2. Click the "New +" button in the top right corner
3. Select "Web Service"
4. Click "Connect account" next to GitHub (if not already connected)
5. Find and select "pruthviraj/smart-attendance-system" repository
6. Click "Connect"

### STEP 4: Configure Your Web Service
Fill in these settings:
- **Name**: smart-attendance-system
- **Region**: Choose the region closest to you
- **Branch**: main
- **Root Directory**: Leave empty
- **Environment**: Python 3
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Instance Type**: Free

Click "Advanced" to open more options.

### STEP 5: Set Environment Variables
In the "Advanced" section, add these environment variables:

1. Click "Add Environment Variable"
2. Add:
   - Key: `ADMIN_EMAIL`
   - Value: `pruthvirajpedgaonkar039@gmail.com`
3. Click "Add Environment Variable"
4. Add:
   - Key: `ADMIN_PASSWORD`
   - Value: `Pruthviraj@123`
5. Click "Add Environment Variable"
6. Add:
   - Key: `PYTHONPATH`
   - Value: `/opt/render/project/src/backend`

### STEP 6: Create Web Service
1. Click the "Create Web Service" button at the bottom
2. Wait 5-10 minutes for deployment to complete
3. Watch the build logs to see progress

### STEP 7: Access Your Website
1. Once deployment is complete, you'll see a URL like:
   `https://smart-attendance-system-XXXX.onrender.com`
2. Click this URL to access your website
3. Test the admin login:
   - Email: pruthvirajpedgaonkar039@gmail.com
   - Password: Pruthviraj@123

## 🧪 Testing Your Deployment

### Check API Health
Visit: `https://your-url.onrender.com/`
You should see a JSON response with system information.

### Test Admin Login
1. Go to your website URL
2. Click "Admin Login"
3. Enter:
   - Email: pruthvirajpedgaonkar039@gmail.com
   - Password: Pruthviraj@123
4. You should be logged into the admin dashboard

## 🔄 Auto-Deployment

Your website will automatically update whenever you push changes to GitHub:
```bash
# Make changes to your code
git add .
git commit -m "Your changes"
git push origin main
```

Render will automatically detect the changes and redeploy your application.

## 🆘 Troubleshooting

### If Deployment Fails
1. Check the build logs in Render dashboard
2. Verify your environment variables are set correctly
3. Ensure your requirements.txt file is up to date

### If Website is Not Accessible
1. Check if the deployment completed successfully
2. Verify the URL in your Render dashboard
3. Check if the application is running (status should be "Running")

### Common Issues
1. **Missing dependencies**: Make sure all required packages are in requirements.txt
2. **Incorrect start command**: Verify the start command matches your project structure
3. **Environment variables**: Double-check all environment variables are set

## 🎉 Success Indicators

✅ You'll know it worked when:
- Render dashboard shows "Live" status
- Your URL loads in the browser
- Admin login works
- API endpoints respond correctly

## 📱 Next Steps: Raspberry Pi Setup

After your website is live:
1. Get your website URL from Render dashboard
2. Update the Pi configuration with your URL
3. Run the Pi automation scripts
4. Your Pi will automatically connect to your live website!

## 📞 Support

If you encounter any issues:
1. Check Render.com documentation
2. Review the build logs in your dashboard
3. Verify all steps were followed correctly