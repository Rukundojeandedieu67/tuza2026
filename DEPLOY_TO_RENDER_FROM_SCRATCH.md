# Complete Guide: Deploy Django App to Render (Free Tier) - From Scratch

This is a comprehensive, beginner-friendly guide to deploy your Django application to Render's free tier, starting from zero.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Step 1: Prepare Your Code](#step-1-prepare-your-code)
3. [Step 2: Push to GitHub](#step-2-push-to-github)
4. [Step 3: Create Render Account](#step-3-create-render-account)
5. [Step 4: Create PostgreSQL Database](#step-5-create-postgresql-database)
6. [Step 5: Create Web Service](#step-6-create-web-service)
7. [Step 6: Configure Environment Variables](#step-7-configure-environment-variables)
8. [Step 7: Deploy and Verify](#step-8-deploy-and-verify)
9. [Step 8: Create Superuser](#step-9-create-superuser)
10. [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before starting, make sure you have:
- ✅ A GitHub account (free)
- ✅ Git installed on your computer
- ✅ Your Django project ready
- ✅ A Render account (we'll create this in Step 3)

---

## Step 1: Prepare Your Code

### 1.1 Verify Your Files

Make sure these files exist in your project root:

- ✅ `build.sh` - Build script (should be executable)
- ✅ `requirements.txt` - Python dependencies
- ✅ `manage.py` - Django management script
- ✅ `render.yaml` - Optional, but helpful for automated setup

### 1.2 Check build.sh

Your `build.sh` should look like this (it should already exist):

```bash
#!/usr/bin/env bash
# Build script for Render deployment
set -o errexit  # Exit on error

echo "Starting build process..."

# Install Python dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Collect static files (required for WhiteNoise)
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Run migrations
echo "Running migrations..."
python manage.py migrate --noinput

echo "Build completed successfully!"
```

**Make it executable** (if on Linux/Mac):
```bash
chmod +x build.sh
```

**On Windows**, the file permissions will be set automatically when you push to GitHub.

### 1.3 Verify requirements.txt

Your `requirements.txt` should include:
- Django
- gunicorn (for production server)
- psycopg2-binary (for PostgreSQL)
- whitenoise (for static files)
- python-decouple (for environment variables)
- All other dependencies

### 1.4 Ensure .env is in .gitignore

Make sure `.env` is in your `.gitignore` file (it should already be there). Never commit sensitive information!

### 1.5 Test Locally (Optional but Recommended)

Before deploying, test that your app works:
```bash
# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Test the server
python manage.py runserver
```

---

## Step 2: Push to GitHub

### 2.1 Initialize Git (if not already done)

If you haven't initialized Git yet:

```bash
# Navigate to your project directory
cd "C:\Users\Jean De\tuza"

# Initialize Git (if not already done)
git init

# Add all files
git add .

# Make your first commit
git commit -m "Initial commit - Ready for Render deployment"
```

### 2.2 Create GitHub Repository

1. Go to https://github.com
2. Click the **"+"** icon in the top right → **"New repository"**
3. Repository name: `irondo-rwanda` (or any name you prefer)
4. Description: "IRONDO Rwanda Django Application"
5. Choose **Public** (free tier) or **Private** (if you have GitHub Pro)
6. **DO NOT** check "Initialize with README" (you already have files)
7. Click **"Create repository"**

### 2.3 Push Your Code

GitHub will show you commands. Use these:

```bash
# Add the remote repository (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/irondo-rwanda.git

# Rename branch to main (if needed)
git branch -M main

# Push your code
git push -u origin main
```

**If you get authentication errors:**
- Use a Personal Access Token instead of password
- Go to GitHub → Settings → Developer settings → Personal access tokens → Generate new token
- Give it `repo` permissions
- Use the token as your password when pushing

---

## Step 3: Create Render Account

1. Go to **https://render.com**
2. Click **"Get Started for Free"** or **"Sign Up"**
3. Choose **"Sign up with GitHub"** (recommended - easier integration)
4. Authorize Render to access your GitHub account
5. Complete the signup process

**You're now ready to deploy!**

---

## Step 4: Create PostgreSQL Database

**Important:** Create the database BEFORE creating the web service.

### 4.1 Create Database

1. In Render dashboard, click **"New +"** button (top right)
2. Select **"PostgreSQL"**
3. Fill in the form:
   - **Name**: `irondo-db` (or any name you prefer)
   - **Database**: `irondo_rwanda` (or leave default)
   - **User**: Leave default or customize
   - **Region**: Choose closest to you (e.g., "Oregon (US West)" or "Frankfurt (EU)")
   - **PostgreSQL Version**: Leave default (latest)
   - **Plan**: Select **"Free"**
4. Click **"Create Database"**

### 4.2 Wait for Database Creation

- This takes 1-2 minutes
- You'll see "Available" when it's ready

### 4.3 Copy Database Connection Info

**You'll need this later!** Click on your database to see:
- **Internal Database URL** (starts with `postgresql://...`)
- Or individual values:
  - Database name
  - User
  - Password
  - Host
  - Port

**Keep this tab open** - you'll need these values in Step 6.

---

## Step 5: Create Web Service

### 5.1 Start Web Service Creation

1. In Render dashboard, click **"New +"** button
2. Select **"Web Service"**

### 5.2 Connect GitHub Repository

1. Click **"Connect account"** if not already connected
2. Authorize Render to access your repositories
3. Find and select your repository (`irondo-rwanda` or whatever you named it)
4. Click **"Connect"**

### 5.3 Configure Basic Settings

Fill in the form:

- **Name**: `irondo-rwanda` (this will be part of your URL: `irondo-rwanda.onrender.com`)
- **Environment**: Select **"Python 3"**
- **Region**: Choose same region as your database (for better performance)
- **Branch**: `main` (or `master` if that's your default branch)
- **Root Directory**: Leave **empty** (unless your Django app is in a subfolder)
- **Build Command**:** Enter: `./build.sh`
- **Start Command**: Enter: `gunicorn irondo_rwanda.wsgi:application`
  - ⚠️ **Important:** Replace `irondo_rwanda` with your actual Django project name if different
- **Plan**: Select **"Free"**

### 5.4 Advanced Settings (Click "Advanced")

- **Auto-Deploy**: Keep **"Yes"** (deploys automatically on git push)
- **Health Check Path**: Leave empty or set to `/` or `/admin/`

**Don't click "Create Web Service" yet!** We need to set environment variables first.

---

## Step 6: Configure Environment Variables

This is **critical** for your app to work correctly.

### 6.1 Add Environment Variables

In the "Environment Variables" section, click **"Add Environment Variable"** and add these one by one:

#### Required Variables:

1. **DJANGO_ENV**
   - Key: `DJANGO_ENV`
   - Value: `production`

2. **SECRET_KEY**
   - Key: `SECRET_KEY`
   - Value: Generate a secure key using one of these methods:
     - **Option A (Recommended):** Click the "Generate" button next to the value field in Render
     - **Option B:** Generate locally:
       ```bash
       python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
       ```
     - Copy the generated key and paste it as the value

3. **DEBUG**
   - Key: `DEBUG`
   - Value: `False` (must be False in production!)

4. **ALLOWED_HOSTS**
   - Key: `ALLOWED_HOSTS`
   - Value: `irondo-rwanda.onrender.com`
     - ⚠️ Replace `irondo-rwanda` with your actual service name from Step 5.3

5. **CSRF_TRUSTED_ORIGINS**
   - Key: `CSRF_TRUSTED_ORIGINS`
   - Value: `https://irondo-rwanda.onrender.com`
     - ⚠️ Replace with your actual service name

6. **CORS_ALLOWED_ORIGINS** (if you have API endpoints)
   - Key: `CORS_ALLOWED_ORIGINS`
   - Value: `https://irondo-rwanda.onrender.com`
     - ⚠️ Replace with your actual service name

#### Database Variables:

Go back to your database tab (from Step 4) and add these:

7. **DB_ENGINE**
   - Key: `DB_ENGINE`
   - Value: `django.db.backends.postgresql`

8. **DB_NAME**
   - Key: `DB_NAME`
   - Value: Copy from your database settings (usually `irondo_rwanda` or the database name you set)

9. **DB_USER**
   - Key: `DB_USER`
   - Value: Copy from your database settings

10. **DB_PASSWORD**
    - Key: `DB_PASSWORD`
    - Value: Copy from your database settings (the password)

11. **DB_HOST**
    - Key: `DB_HOST`
    - Value: Copy from your database settings (the hostname, usually something like `dpg-xxxxx-a.oregon-postgres.render.com`)

12. **DB_PORT**
    - Key: `DB_PORT`
    - Value: `5432` (standard PostgreSQL port)

### 6.2 Link Database (Alternative Method)

Instead of manually adding DB_* variables, you can:

1. Scroll down to the **"Connections"** section
2. Click **"Link Database"**
3. Select your database (`irondo-db`)
4. Render will automatically add the DB_* environment variables

**This is easier!** But you still need to add the other variables (DJANGO_ENV, SECRET_KEY, etc.)

---

## Step 7: Deploy and Verify

### 7.1 Create the Service

1. Review all your settings
2. Click **"Create Web Service"** at the bottom
3. Render will start building your application

### 7.2 Monitor the Build

You'll see the build logs in real-time:
- Installing dependencies
- Collecting static files
- Running migrations
- Starting the service

**First build takes 5-10 minutes.** Be patient!

### 7.3 Check for Errors

Watch the logs for:
- ✅ **Success:** "Build completed successfully!"
- ❌ **Errors:** Red text indicating problems

**Common issues:**
- Missing dependencies → Add to `requirements.txt`
- Build script not found → Ensure `build.sh` exists and is in root
- Static files error → Check `STATIC_ROOT` in settings
- Migration errors → Check your models

### 7.4 Get Your App URL

Once deployed, you'll see:
- **Your App URL**: `https://irondo-rwanda.onrender.com`
- Status: **"Live"** (green)

### 7.5 Test Your App

1. Click on your app URL or visit it in a browser
2. You should see your Django app (or a 404 if no root URL is configured)
3. Try accessing:
   - `https://irondo-rwanda.onrender.com/admin/` - Admin panel
   - `https://irondo-rwanda.onrender.com/dashboard/` - Dashboard (if configured)

**If you see errors:**
- Check the "Logs" tab in Render dashboard
- See [Troubleshooting](#troubleshooting) section below

---

## Step 8: Create Superuser

You need a superuser to access the Django admin panel.

### Method 1: Using Render Shell (Recommended)

1. In your Render dashboard, go to your web service
2. Click on **"Shell"** tab (if available on free tier)
3. Run:
   ```bash
   python manage.py createsuperuser
   ```
4. Follow the prompts to create your admin user

**Note:** Free tier may have limited shell access. If Shell is not available, use Method 2.

### Method 2: Using Environment Variables + Script

1. **Add environment variables** in Render:
   - `ADMIN_USERNAME`: `admin` (or your preferred username)
   - `ADMIN_EMAIL`: `admin@example.com` (your email)
   - `ADMIN_PASSWORD`: `YourSecurePassword123!` (use a strong password)

2. **Temporarily modify build.sh** to create superuser:

   Add this to the end of `build.sh` (before the final echo):
   ```bash
   # Create superuser if it doesn't exist
   echo "Creating superuser..."
   python create_superuser.py || echo "Superuser creation skipped or failed"
   ```

3. **Commit and push:**
   ```bash
   git add build.sh
   git commit -m "Add superuser creation to build"
   git push origin main
   ```

4. **Wait for redeployment** (automatic)

5. **Remove the superuser creation line** from `build.sh` after first deployment:
   ```bash
   # Remove the line you added
   git add build.sh
   git commit -m "Remove superuser creation from build"
   git push origin main
   ```

### Method 3: Using Django Management Command

If you have a custom management command, you can add it to `build.sh` temporarily.

---

## Troubleshooting

### Build Fails

**Problem:** Build fails with errors

**Solutions:**
1. Check build logs in Render dashboard
2. Ensure `build.sh` exists and is in the root directory
3. Make sure `build.sh` has proper line endings (Unix format)
4. Verify all dependencies are in `requirements.txt`
5. Check Python version compatibility

**Fix build.sh line endings (if on Windows):**
```bash
# In Git Bash or WSL
dos2unix build.sh
```

### Static Files Not Loading

**Problem:** CSS/JS/images not showing

**Solutions:**
1. Verify `whitenoise` is in `requirements.txt`
2. Check `collectstatic` runs in build logs
3. Ensure `STATIC_ROOT` is set in settings
4. Verify WhiteNoise middleware is in `MIDDLEWARE` (should be automatic from production.py)

### Database Connection Errors

**Problem:** Can't connect to database

**Solutions:**
1. Verify database is created and "Available"
2. Check all DB_* environment variables are set correctly
3. Ensure database is linked to web service (in Connections section)
4. Verify `psycopg2-binary` is in `requirements.txt`
5. Check database host/port are correct

### 500 Internal Server Error

**Problem:** App returns 500 error

**Solutions:**
1. Check application logs in Render dashboard
2. Verify `DEBUG=False` (don't set to True in production!)
3. Check `ALLOWED_HOSTS` includes your Render URL
4. Verify `SECRET_KEY` is set
5. Check `CSRF_TRUSTED_ORIGINS` includes your domain
6. Look for Python errors in logs

### App Sleeps After 15 Minutes

**Problem:** App takes 30+ seconds to load after inactivity

**This is normal for free tier!** Render free tier services:
- Sleep after 15 minutes of inactivity
- Take ~30 seconds to wake up on first request
- This is a limitation of the free tier

**Solutions:**
- Upgrade to paid plan for always-on service
- Use a service like UptimeRobot to ping your app every 10 minutes (keeps it awake)

### Migrations Not Running

**Problem:** Database schema not updated

**Solutions:**
1. Check migrations run in build logs
2. Manually run migrations via Shell (if available):
   ```bash
   python manage.py migrate
   ```
3. Or add to build.sh temporarily

### Can't Access Admin Panel

**Problem:** Admin panel shows errors or can't log in

**Solutions:**
1. Create superuser (see Step 8)
2. Check `LOGIN_URL` in settings
3. Verify admin URLs are configured
4. Check application logs for errors

---

## Important Notes

### Free Tier Limitations

⚠️ **Be aware of these limitations:**

1. **Sleep Mode:** Services sleep after 15 min inactivity
2. **Database:** 1GB storage limit, 90-day retention
3. **Build Time:** Limited build time (keep builds under 10 min)
4. **Bandwidth:** Limited monthly bandwidth
5. **No Shell Access:** Limited shell access on free tier

### Security Checklist

Before going live, ensure:
- [ ] `DEBUG=False` in production
- [ ] `SECRET_KEY` is set and secure (not the default)
- [ ] `ALLOWED_HOSTS` includes your domain
- [ ] `CSRF_TRUSTED_ORIGINS` configured
- [ ] Database credentials are in environment variables (not in code)
- [ ] `.env` file is in `.gitignore`
- [ ] No sensitive data committed to Git

### Updating Your App

To update your app after deployment:

1. Make changes to your code
2. Commit changes:
   ```bash
   git add .
   git commit -m "Your update message"
   git push origin main
   ```
3. Render will automatically detect and redeploy
4. Monitor the build logs

---

## Quick Reference

### Your URLs
- **App**: `https://irondo-rwanda.onrender.com`
- **Admin**: `https://irondo-rwanda.onrender.com/admin/`
- **Dashboard**: `https://irondo-rwanda.onrender.com/dashboard/`

### Key Files
- `build.sh` - Build script
- `requirements.txt` - Dependencies
- `render.yaml` - Optional auto-config
- `irondo_rwanda/settings/production.py` - Production settings

### Environment Variables Checklist
- [ ] `DJANGO_ENV=production`
- [ ] `SECRET_KEY=<generated>`
- [ ] `DEBUG=False`
- [ ] `ALLOWED_HOSTS=<your-url>`
- [ ] `CSRF_TRUSTED_ORIGINS=<your-url>`
- [ ] `DB_ENGINE=django.db.backends.postgresql`
- [ ] `DB_NAME=<from-database>`
- [ ] `DB_USER=<from-database>`
- [ ] `DB_PASSWORD=<from-database>`
- [ ] `DB_HOST=<from-database>`
- [ ] `DB_PORT=5432`

---

## Next Steps

After successful deployment:

1. ✅ Create superuser and log into admin
2. ✅ Set up initial data (locations, users, etc.)
3. ✅ Configure email settings (if needed)
4. ✅ Set up monitoring (optional)
5. ✅ Consider custom domain (paid feature)
6. ✅ Set up backups (important for production)

---

## Support Resources

- **Render Documentation**: https://render.com/docs
- **Render Community**: https://community.render.com
- **Django Deployment Guide**: https://docs.djangoproject.com/en/stable/howto/deployment/
- **Your Project Docs**: Check `RENDER_DEPLOYMENT.md` and `QUICK_START_RENDER.md`

---

## Congratulations! 🎉

You've successfully deployed your Django application to Render's free tier!

Your app is now live at: `https://irondo-rwanda.onrender.com`

If you encounter any issues, refer to the [Troubleshooting](#troubleshooting) section or check the Render logs.

