# Quick Start: Deploy to Render (5 Minutes)

## Prerequisites
- GitHub account
- Code pushed to GitHub
- Render account (free)

## Steps

### 1. Push Code to GitHub
```bash
git add .
git commit -m "Ready for Render deployment"
git push origin main
```

### 2. Create Render Account
- Go to https://render.com
- Sign up with GitHub

### 3. Create Database First
1. Click "New +" → "PostgreSQL"
2. Name: `irondo-db`
3. Plan: **Free**
4. Click "Create Database"
5. **Copy the Internal Database URL** (you'll need it)

### 4. Create Web Service
1. Click "New +" → "Web Service"
2. Connect your GitHub repository
3. Select your repository

### 5. Configure Service
- **Name**: `irondo-rwanda`
- **Environment**: `Python 3`
- **Region**: Choose closest to you
- **Branch**: `main` (or your main branch)
- **Root Directory**: Leave empty (or `.` if needed)
- **Build Command**: `./build.sh`
- **Start Command**: `gunicorn irondo_rwanda.wsgi:application`
- **Plan**: **Free**

### 6. Set Environment Variables
Click "Advanced" → "Add Environment Variable" and add:

```
DJANGO_ENV=production
SECRET_KEY=<click "Generate" or use a long random string>
DEBUG=False
ALLOWED_HOSTS=irondo-rwanda.onrender.com
CSRF_TRUSTED_ORIGINS=https://irondo-rwanda.onrender.com
CORS_ALLOWED_ORIGINS=https://irondo-rwanda.onrender.com
```

### 7. Link Database
1. Scroll to "Connections"
2. Click "Link Database"
3. Select `irondo-db`
4. Render will auto-add DB_* variables

### 8. Deploy
Click "Create Web Service" and wait for deployment (5-10 minutes)

### 9. Create Superuser (After First Deploy)

**Option A: Via Render Shell** (Recommended)
1. Go to your service → "Shell"
2. Run: `python manage.py createsuperuser_custom`
3. Follow the interactive prompts

**Option B: Via Environment Variables**
1. Add to environment variables in Render:
   ```
   ADMIN_USERNAME=admin
   ADMIN_EMAIL=admin@example.com
   ADMIN_PASSWORD=your-secure-password
   ADMIN_PHONE=+250788000000
   ADMIN_ROLE=village_leader
   ```
2. In Render Shell, run: `python manage.py create_superuser_simple`

**Option C: Standalone Script**
1. Set environment variables (same as Option B)
2. In Render Shell, run: `python create_superuser.py`

**📖 For detailed instructions, see `CREATE_SUPERUSER_GUIDE.md`**

### 10. Access Your App
- **App URL**: `https://irondo-rwanda.onrender.com`
- **Dashboard**: `https://irondo-rwanda.onrender.com/dashboard/`
- **Admin**: `https://irondo-rwanda.onrender.com/admin/`

## Important Notes

⚠️ **Free Tier Limitations:**
- App sleeps after 15 min inactivity (first request takes ~30s)
- 1GB database storage
- Limited build time

✅ **What's Configured:**
- WhiteNoise for static files (no CDN needed)
- PostgreSQL database
- Production security settings
- Automatic migrations
- Static file collection

## Troubleshooting

**Build fails?**
- Check build logs in Render dashboard
- Ensure `build.sh` exists and is executable
- Verify all dependencies in `requirements.txt`

**Static files not loading?**
- WhiteNoise is configured
- Check build logs for `collectstatic` output

**Database errors?**
- Verify database is linked
- Check DB_* environment variables are set

**500 errors?**
- Check application logs
- Verify `ALLOWED_HOSTS` includes your Render URL
- Ensure `SECRET_KEY` is set

## Next Steps

1. Set up custom domain (optional, paid feature)
2. Configure email settings (if needed)
3. Set up monitoring (optional)
4. Create initial data (locations, users, etc.)

## Support

- Full guide: See `RENDER_DEPLOYMENT.md`
- Render Docs: https://render.com/docs
- Check logs: Render Dashboard → Your Service → Logs

