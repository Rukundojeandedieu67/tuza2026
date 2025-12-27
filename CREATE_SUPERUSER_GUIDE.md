# How to Create a Superuser on Render

This guide explains multiple ways to create a superuser after deploying to Render.

## Method 1: Using Django Management Command (Recommended)

### Via Render Shell (if available)

1. Go to your Render dashboard
2. Select your web service
3. Click on "Shell" tab
4. Run:
   ```bash
   python manage.py createsuperuser_custom
   ```
5. Follow the interactive prompts

### Via Environment Variables (Non-Interactive)

1. In Render dashboard, go to your web service
2. Navigate to "Environment" tab
3. Add these environment variables:
   ```
   ADMIN_USERNAME=admin
   ADMIN_EMAIL=admin@irondo-rwanda.com
   ADMIN_PASSWORD=your-secure-password-here
   ADMIN_PHONE=+250788000000
   ADMIN_ROLE=village_leader
   ```
4. Save the environment variables
5. In Render Shell, run:
   ```bash
   python manage.py create_superuser_simple
   ```

## Method 2: Using Standalone Script

1. Set environment variables in Render (same as Method 1)
2. In Render Shell, run:
   ```bash
   python create_superuser.py
   ```

## Method 3: Add to Build Script (One-Time Setup)

**⚠️ Only use this for initial setup, then remove it!**

1. Edit `build.sh`
2. Add this line at the end (before the final echo):
   ```bash
   # Create superuser if environment variables are set
   if [ ! -z "$ADMIN_USERNAME" ] && [ ! -z "$ADMIN_EMAIL" ] && [ ! -z "$ADMIN_PASSWORD" ]; then
       python create_superuser.py
   fi
   ```
2. Set environment variables in Render
3. Deploy (this will create the superuser during build)
4. **Remove the lines from build.sh after first successful deployment**

## Method 4: Using Django Admin (If Accessible)

If you can access the admin panel but can't log in:

1. Visit: `https://your-app.onrender.com/admin/`
2. If you see a login page, you need to create a superuser first
3. Use one of the methods above

## Method 5: Interactive Command with Arguments

In Render Shell:
```bash
python manage.py createsuperuser_custom \
  --username admin \
  --email admin@example.com \
  --phone +250788000000 \
  --role village_leader
```

Then enter password when prompted.

## Available Roles

- `member` - Irondo Member
- `shift_leader` - Shift Leader
- `village_leader` - Village Leader (recommended for admin)
- `cell_leader` - Cell Leader
- `sector_leader` - Sector Leader
- `district_leader` - District Leader

## Verification

After creating the superuser:

1. Visit: `https://your-app.onrender.com/admin/`
2. Log in with your credentials
3. You should see the Django admin interface

## Troubleshooting

### "Command not found"
- Make sure you're in the correct directory
- Try: `python3 manage.py createsuperuser_custom`

### "Module not found"
- Ensure you're running from the project root
- Check that all dependencies are installed

### "User already exists"
- The user was already created
- Try logging in with those credentials
- Or use a different username

### "Phone number already exists"
- Use a different phone number
- Or update the existing user

### "Permission denied"
- Make sure you're using Render Shell, not SSH
- Check that the build completed successfully

## Security Notes

⚠️ **Important:**
- Never commit passwords to git
- Always use environment variables for sensitive data
- Change default passwords immediately after first login
- Remove any superuser creation code from build scripts after initial setup

## Quick Reference

**Interactive Command:**
```bash
python manage.py createsuperuser_custom
```

**From Environment Variables:**
```bash
python manage.py create_superuser_simple
```

**Standalone Script:**
```bash
python create_superuser.py
```

**Required Environment Variables:**
- `ADMIN_USERNAME`
- `ADMIN_EMAIL`
- `ADMIN_PASSWORD`

**Optional Environment Variables:**
- `ADMIN_PHONE` (default: +250788000000)
- `ADMIN_ROLE` (default: village_leader)

