# 🔐 GitHub Authentication Fix Guide

## 🎯 Problem Identified

GitHub no longer supports password authentication for Git operations. You need to use a Personal Access Token (PAT) instead.

## 🛠️ Solution: Set Up Personal Access Token

### STEP 1: Create a Personal Access Token

1. Go to https://github.com/settings/tokens
2. Click "Generate new token" (classic)
3. Give it a name like "Smart Attendance Deployment"
4. Set expiration (recommend "No expiration" for convenience)
5. Select scopes:
   - ✅ repo (full control of private repositories)
   - ✅ workflow (update GitHub Actions workflow files)
   - ✅ write:packages (upload packages)
6. Click "Generate token"
7. **COPY THE TOKEN** (you won't see it again!)

### STEP 2: Update Git Remote URL

Run these commands in your terminal:

```bash
cd /Users/pruthviraj/smart-attendance
git remote set-url origin https://YOUR_USERNAME:YOUR_TOKEN@github.com/pruthviraj/smart-attendance-system.git
```

Replace:
- `YOUR_USERNAME` with your GitHub username (pruthviraj)
- `YOUR_TOKEN` with the Personal Access Token you just created

Example:
```bash
git remote set-url origin https://pruthviraj:ghp_XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX@github.com/pruthviraj/smart-attendance-system.git
```

### STEP 3: Test Authentication

```bash
cd /Users/pruthviraj/smart-attendance
git push origin main
```

This should now work without prompting for username/password.

## 🔄 Alternative: Use SSH Authentication

### STEP 1: Generate SSH Key (if you don't have one)

```bash
ssh-keygen -t ed25519 -C "pruthvirajpedgaonkar039@gmail.com"
```

Press Enter to accept the default file location.
Optionally enter a passphrase (or leave empty for no passphrase).

### STEP 2: Add SSH Key to SSH Agent

```bash
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519
```

### STEP 3: Add SSH Key to GitHub

1. Copy your public key:
   ```bash
   cat ~/.ssh/id_ed25519.pub
   ```
2. Go to https://github.com/settings/keys
3. Click "New SSH key"
4. Paste your key in the "Key" field
5. Give it a title like "Smart Attendance System"
6. Select type "Authentication"
7. Click "Add SSH key"

### STEP 4: Update Git Remote to Use SSH

```bash
cd /Users/pruthviraj/smart-attendance
git remote set-url origin git@github.com:pruthviraj/smart-attendance-system.git
```

### STEP 5: Test SSH Authentication

```bash
cd /Users/pruthviraj/smart-attendance
git push origin main
```

## 🚀 After Authentication is Fixed

Once you've fixed the authentication, you can continue with deployment:

### Option 1: One-Click Launch
```bash
cd /Users/pruthviraj/smart-attendance
./launch_now.sh
```

### Option 2: Manual Deployment to Render.com
1. Go to https://render.com
2. Sign up or log in
3. Create a new Web Service
4. Connect your GitHub repository
5. Use these settings:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Environment Variables:
     - ADMIN_EMAIL = pruthvirajpedgaonkar039@gmail.com
     - ADMIN_PASSWORD = Pruthviraj@123
     - PYTHONPATH = /opt/render/project/src/backend

## 📞 Need Help?

If you're still having issues:

1. Check that your repository exists at: https://github.com/pruthviraj/smart-attendance-system
2. Verify you have write access to the repository
3. Make sure the repository is not private if you're using a free Render.com account

## 🎯 Admin Credentials for Your Website

Once deployed, access your admin dashboard with:
- Email: pruthvirajpedgaonkar039@gmail.com
- Password: Pruthviraj@123

Your Smart Attendance System will be live in 10-15 minutes after deployment! 🚀