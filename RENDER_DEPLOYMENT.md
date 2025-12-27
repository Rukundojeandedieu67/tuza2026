# Deploying IRONDO RWANDA to Render (Free Tier)

This guide will help you deploy your Django application to Render's free tier. Since the free tier has limited shell access, we've configured everything to work automatically.

## Prerequisites

1. A GitHub account
2. Your code pushed to a GitHub repository
3. A Render account (sign up at https://render.com)

## Step-by-Step Deployment

### Option 1: Using render.yaml (Recommended - Automated)

1. **Push your code to GitHub**
   ```bash
   git add .
   git commit -m "Prepare for Render deployment"
   git push origin main
   ```

2. **Create a new Web Service on Render**
   - Go to https://dashboard.render.com
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Select your repository

3. **Configure the service** (Render will auto-detect from render.yaml):
   - **Name**: `irondo-rwanda` (or your preferred name)
   - **Environment**: `Python 3`
   - **Build Command**: `./build.sh` (auto-filled from render.yaml)
   - **Start Command**: `gunicorn irondo_rwanda.wsgi:application` (auto-filled)
   - **Plan**: Free

4. **Set Environment Variables**
   Render will automatically create the database and link it. You need to manually set:
   
   - `DJANGO_ENV`: `production`
   - `SECRET_KEY`: Generate a secure key (Render can auto-generate this)
   - `DEBUG`: `False`
   - `ALLOWED_HOSTS`: Your Render URL (e.g., `irondo-rwanda.onrender.com`)
   - `CSRF_TRUSTED_ORIGINS`: `https://irondo-rwanda.onrender.com` (replace with your URL)
   - `CORS_ALLOWED_ORIGINS`: `https://irondo-rwanda.onrender.com` (if using API)

5. **Create PostgreSQL Database**
   - Click "New +" → "PostgreSQL"
   - Name: `irondo-db`
   - Plan: Free
   - Render will automatically link it via environment variables

6. **Deploy**
   - Click "Create Web Service"
   - Render will build and deploy your application

### Option 2: Manual Configuration (If render.yaml doesn't work)

If you prefer manual setup or render.yaml isn't working:

1. **Create Web Service**
   - Name: `irondo-rwanda`
   - Environment: `Python 3`
   - Build Command: `./build.sh`
   - Start Command: `gunicorn irondo_rwanda.wsgi:application`
   - Plan: Free

2. **Create PostgreSQL Database**
   - Name: `irondo-db`
   - Plan: Free

3. **Set Environment Variables** (in Web Service settings):
   ```
   DJANGO_ENV=production
   SECRET_KEY=<generate-a-secure-key>
   DEBUG=False
   ALLOWED_HOSTS=irondo-rwanda.onrender.com
   DB_ENGINE=django.db.backends.postgresql
   DB_NAME=<from-database-settings>
   DB_USER=<from-database-settings>
   DB_PASSWORD=<from-database-settings>
   DB_HOST=<from-database-settings>
   DB_PORT=<from-database-settings>
   CSRF_TRUSTED_ORIGINS=https://irondo-rwanda.onrender.com
   CORS_ALLOWED_ORIGINS=https://irondo-rwanda.onrender.com
   ```

4. **Link Database**
   - In your Web Service settings, go to "Connections"
   - Link the `irondo-db` database

## Post-Deployment Steps

### 1. Create Superuser (First Time Only)

Since the free tier has limited shell access, you have two options:

**Option A: Use Django Admin via Web Interface**
- After first deployment, visit: `https://your-app.onrender.com/admin/`
- If you can't log in, you'll need to create a superuser

**Option B: Create Superuser via Management Command**
- Add this to your build.sh temporarily:
  ```bash
  echo "from core.models import User; User.objects.create_superuser('admin', 'admin@example.com', 'your-password') if not User.objects.filter(username='admin').exists() else None" | python manage.py shell
  ```
- Or use Render's shell (if available) to run:
  ```bash
  python manage.py createsuperuser
  ```

### 2. Verify Deployment

1. Visit your app URL: `https://your-app.onrender.com`
2. Check the dashboard: `https://your-app.onrender.com/dashboard/`
3. Test admin panel: `https://your-app.onrender.com/admin/`

### 3. Initial Data Setup

You may need to create initial data (locations, users, etc.). You can:
- Use Django admin interface
- Create a management command for initial data
- Use fixtures

## Important Notes for Free Tier

1. **Sleep Mode**: Free tier services sleep after 15 minutes of inactivity. First request after sleep takes ~30 seconds.

2. **Database Limits**: Free PostgreSQL has 1GB storage and 90-day retention.

3. **Build Time**: Free tier has limited build time. Keep builds under 10 minutes.

4. **Static Files**: WhiteNoise is configured to serve static files automatically (no CDN needed for free tier).

5. **Environment Variables**: All sensitive data should be in environment variables, not in code.

## Troubleshooting

### Build Fails

1. Check build logs in Render dashboard
2. Ensure `build.sh` is executable: `chmod +x build.sh`
3. Verify all dependencies are in `requirements.txt`

### Static Files Not Loading

1. WhiteNoise is configured in `production.py`
2. Ensure `collectstatic` runs in build script
3. Check `STATIC_ROOT` is set correctly

### Database Connection Issues

1. Verify database environment variables are set correctly
2. Check database is linked to web service
3. Ensure `psycopg2-binary` is in requirements.txt

### 500 Errors

1. Check application logs in Render dashboard
2. Verify `DEBUG=False` in production
3. Check `ALLOWED_HOSTS` includes your Render URL
4. Verify `SECRET_KEY` is set

### Migrations Not Running

- Migrations run in `build.sh`
- If issues occur, you can run them manually via Render shell (if available) or add to start command

## Updating Your Application

1. Push changes to GitHub
2. Render will automatically detect and redeploy
3. Or manually trigger deployment from Render dashboard

## Security Checklist

- [ ] `DEBUG=False` in production
- [ ] `SECRET_KEY` is set and secure
- [ ] `ALLOWED_HOSTS` is configured
- [ ] `CSRF_TRUSTED_ORIGINS` includes your domain
- [ ] Database credentials are in environment variables
- [ ] SSL/HTTPS is enabled (automatic on Render)

## Support

- Render Docs: https://render.com/docs
- Render Community: https://community.render.com
- Django Deployment: https://docs.djangoproject.com/en/stable/howto/deployment/

## Quick Reference

**Your App URL**: `https://your-app-name.onrender.com`
**Admin Panel**: `https://your-app-name.onrender.com/admin/`
**Dashboard**: `https://your-app-name.onrender.com/dashboard/`
**API**: `https://your-app-name.onrender.com/api/` (if configured)

