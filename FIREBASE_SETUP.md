# Firebase Setup Guide for Smart Attendance System

## Step 1: Create Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Click "Add project" or "Create a project"
3. Enter project name (e.g., "smart-attendance-system")
4. Choose whether to enable Google Analytics (optional)
5. Click "Create project"

## Step 2: Enable Authentication

1. In Firebase Console, go to "Authentication" in the left sidebar
2. Click "Get started"
3. Go to "Sign-in method" tab
4. Enable "Email/Password" provider
5. Click "Save"

## Step 3: Get Web App Configuration

1. In Firebase Console, click the gear icon (Settings) → "Project settings"
2. Scroll down to "Your apps" section
3. Click the "</>" icon to add a web app
4. Enter app name (e.g., "Smart Attendance Frontend")
5. Click "Register app"
6. Copy the configuration object that looks like this:

```javascript
const firebaseConfig = {
  apiKey: "your-api-key",
  authDomain: "your-project.firebaseapp.com",
  projectId: "your-project-id",
  storageBucket: "your-project.appspot.com",
  messagingSenderId: "123456789",
  appId: "your-app-id"
};
```

## Step 4: Update Frontend Configuration

Replace the placeholder values in `frontend/src/firebaseConfig.js` with your actual values from Step 3.

## Step 5: Generate Service Account Key for Backend

1. In Firebase Console, go to "Project settings" → "Service accounts" tab
2. Click "Generate new private key"
3. Download the JSON file
4. Rename it to `firebase-service-account.json`
5. Place it in the `backend/` directory (same level as requirements.txt)

⚠️ **IMPORTANT**: Add `firebase-service-account.json` to your `.gitignore` file to avoid committing sensitive credentials!

## Step 6: Create .gitignore (if not exists)

Create a `.gitignore` file in your project root:

```
# Firebase credentials
firebase-service-account.json

# Python
__pycache__/
*.pyc
.venv/
.env

# Node
node_modules/
.env.local
.env.development.local
.env.test.local
.env.production.local

# IDE
.vscode/
.idea/
```

## Step 7: Test Configuration

After completing the setup:
1. Start the backend server
2. Start the frontend server  
3. Try registering a new user
4. Check if authentication works properly

## Troubleshooting

- If you get CORS errors, make sure your frontend URL is added to Firebase Authentication → Settings → Authorized domains
- If backend can't find service account, ensure the file is in the correct location
- Check browser console for detailed error messages