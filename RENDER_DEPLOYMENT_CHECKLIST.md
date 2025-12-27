# Render Deployment Checklist

Use this checklist as you go through the deployment process. Check off each item as you complete it.

## Pre-Deployment

- [ ] **Code is ready**
  - [ ] All features tested locally
  - [ ] No sensitive data in code (SECRET_KEY, passwords, etc.)
  - [ ] `.env` is in `.gitignore`
  - [ ] `build.sh` exists and is correct
  - [ ] `requirements.txt` has all dependencies

- [ ] **GitHub Setup**
  - [ ] Git repository initialized
  - [ ] GitHub account created
  - [ ] Repository created on GitHub
  - [ ] Code pushed to GitHub
  - [ ] Can see code on GitHub website

## Render Account Setup

- [ ] **Render Account**
  - [ ] Signed up at render.com
  - [ ] Connected GitHub account
  - [ ] Can see Render dashboard

## Database Setup

- [ ] **PostgreSQL Database**
  - [ ] Created PostgreSQL database on Render
  - [ ] Selected "Free" plan
  - [ ] Database shows "Available" status
  - [ ] Copied database connection info (or saved Internal Database URL)

## Web Service Setup

- [ ] **Web Service Configuration**
  - [ ] Clicked "New +" → "Web Service"
  - [ ] Connected GitHub repository
  - [ ] Selected correct repository
  - [ ] Set name (e.g., `irondo-rwanda`)
  - [ ] Set environment to "Python 3"
  - [ ] Set build command: `./build.sh`
  - [ ] Set start command: `gunicorn irondo_rwanda.wsgi:application`
  - [ ] Selected "Free" plan

## Environment Variables

- [ ] **Required Variables Set**
  - [ ] `DJANGO_ENV` = `production`
  - [ ] `SECRET_KEY` = (generated secure key)
  - [ ] `DEBUG` = `False`
  - [ ] `ALLOWED_HOSTS` = `your-app-name.onrender.com`
  - [ ] `CSRF_TRUSTED_ORIGINS` = `https://your-app-name.onrender.com`
  - [ ] `CORS_ALLOWED_ORIGINS` = `https://your-app-name.onrender.com` (if needed)

- [ ] **Database Variables Set**
  - [ ] `DB_ENGINE` = `django.db.backends.postgresql`
  - [ ] `DB_NAME` = (from database settings)
  - [ ] `DB_USER` = (from database settings)
  - [ ] `DB_PASSWORD` = (from database settings)
  - [ ] `DB_HOST` = (from database settings)
  - [ ] `DB_PORT` = `5432`
  - [ ] OR: Database linked via "Connections" section

## Deployment

- [ ] **Service Created**
  - [ ] Clicked "Create Web Service"
  - [ ] Build started successfully
  - [ ] Watched build logs
  - [ ] Build completed without errors
  - [ ] Service shows "Live" status

- [ ] **Verification**
  - [ ] App URL accessible: `https://your-app.onrender.com`
  - [ ] No 500 errors
  - [ ] Admin panel accessible: `https://your-app.onrender.com/admin/`
  - [ ] Dashboard accessible (if configured)
  - [ ] Static files loading (CSS/JS/images)

## Post-Deployment

- [ ] **Superuser Created**
  - [ ] Created superuser account
  - [ ] Can log into admin panel
  - [ ] Admin panel works correctly

- [ ] **Initial Setup**
  - [ ] Database migrations applied
  - [ ] Initial data created (if needed)
  - [ ] Tested key features
  - [ ] Verified all pages work

## Security Check

- [ ] **Security Verified**
  - [ ] `DEBUG=False` in production
  - [ ] `SECRET_KEY` is not default value
  - [ ] No sensitive data in code
  - [ ] `.env` not committed to Git
  - [ ] `ALLOWED_HOSTS` configured correctly
  - [ ] HTTPS working (automatic on Render)

## Documentation

- [ ] **Documentation Updated**
  - [ ] Saved app URL
  - [ ] Saved admin credentials (securely)
  - [ ] Noted any custom configurations
  - [ ] Team members informed (if applicable)

---

## Quick Reference

**Your App URL:** `https://____________________.onrender.com`

**Admin URL:** `https://____________________.onrender.com/admin/`

**Admin Username:** `____________________`

**Admin Password:** `____________________` (store securely!)

**Database Name:** `____________________`

**Render Dashboard:** https://dashboard.render.com

---

## Notes

_Use this space to jot down any important information during deployment:_

```
Date deployed: ____________________
Service name: ____________________
Database name: ____________________
Any issues encountered: ____________________
Solutions applied: ____________________
```

---

## Troubleshooting Log

_If you encounter issues, note them here:_

| Issue | Solution | Status |
|-------|----------|--------|
|       |          |        |
|       |          |        |
|       |          |        |

---

**Congratulations when all items are checked!** 🎉

Your Django app is now live on Render!

