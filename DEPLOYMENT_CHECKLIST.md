# Deployment Checklist

Use this checklist to ensure your IRONDO RWANDA deployment is complete and secure.

## Pre-Deployment

- [ ] Review and update `env.example` with all required variables
- [ ] Create `.env` file from `env.example` (never commit this file)
- [ ] Generate a strong `SECRET_KEY` (use: `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`)
- [ ] Set `DEBUG=False` in production `.env`
- [ ] Configure `ALLOWED_HOSTS` with your domain(s)
- [ ] Set `DJANGO_ENV=production` in `.env`

## Server Setup

- [ ] Server OS updated and secured
- [ ] Firewall configured (UFW recommended)
- [ ] SSH key-based authentication enabled
- [ ] Fail2ban installed and configured
- [ ] Regular security updates scheduled

## Database

- [ ] PostgreSQL installed and running
- [ ] Database created (`irondo_rwanda`)
- [ ] Database user created with secure password
- [ ] Database user has appropriate permissions
- [ ] Database backup script configured (`backup_db.sh`)
- [ ] Backup cron job scheduled
- [ ] Test database restore procedure

## Application

- [ ] Python 3.8+ installed
- [ ] Virtual environment created
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] Environment variables configured (`.env`)
- [ ] Database migrations run (`python manage.py migrate`)
- [ ] Static files collected (`python manage.py collectstatic`)
- [ ] Superuser created
- [ ] Test application starts successfully

## Gunicorn

- [ ] Gunicorn installed
- [ ] `gunicorn_config.py` configured
- [ ] Systemd service file created (`systemd/irondo.service.example`)
- [ ] Service enabled and started
- [ ] Service auto-restarts on failure
- [ ] Logs accessible and monitored

## Nginx

- [ ] Nginx installed
- [ ] Configuration file created (`nginx.conf.example`)
- [ ] Static files path configured
- [ ] Media files path configured
- [ ] Proxy settings configured
- [ ] SSL certificate obtained (Let's Encrypt)
- [ ] SSL auto-renewal configured
- [ ] HTTP to HTTPS redirect working
- [ ] Security headers configured
- [ ] Nginx configuration tested (`nginx -t`)

## SSL/HTTPS

- [ ] SSL certificate obtained
- [ ] Certificate auto-renewal configured
- [ ] HTTPS working on all pages
- [ ] HTTP redirects to HTTPS
- [ ] Mixed content issues resolved
- [ ] SSL grade checked (A or A+)

## Security

- [ ] `SECRET_KEY` is strong and unique
- [ ] `DEBUG=False` in production
- [ ] `ALLOWED_HOSTS` configured correctly
- [ ] CORS configured for specific origins only
- [ ] `SECURE_SSL_REDIRECT=True`
- [ ] `SESSION_COOKIE_SECURE=True`
- [ ] `CSRF_COOKIE_SECURE=True`
- [ ] HSTS enabled with appropriate settings
- [ ] `CSRF_TRUSTED_ORIGINS` configured
- [ ] Database credentials are secure
- [ ] `.env` file has correct permissions (600)
- [ ] No sensitive data in version control

## Monitoring & Logging

- [ ] Log directory created (`logs/`)
- [ ] Log rotation configured
- [ ] Application logs accessible
- [ ] Nginx logs accessible
- [ ] Gunicorn logs accessible
- [ ] Health check endpoint working (`/health/`)
- [ ] Monitoring setup (optional: Sentry, etc.)
- [ ] Error alerting configured

## Performance

- [ ] Static files served by Nginx
- [ ] Gunicorn workers configured appropriately
- [ ] Database connection pooling enabled
- [ ] Caching configured (optional: Redis)
- [ ] CDN configured for static assets (optional)

## Testing

- [ ] Application accessible via domain
- [ ] Login functionality works
- [ ] Dashboard loads correctly
- [ ] All user roles can access appropriate features
- [ ] API endpoints working
- [ ] USSD endpoint accessible (if applicable)
- [ ] Static files loading correctly
- [ ] Media files accessible (if applicable)
- [ ] Health check returns 200
- [ ] Error pages (404, 500) display correctly

## Backup & Recovery

- [ ] Database backup script tested
- [ ] Backup restoration tested
- [ ] Backup storage location secure
- [ ] Backup retention policy defined
- [ ] Disaster recovery plan documented

## Documentation

- [ ] Deployment documentation reviewed
- [ ] Team members have access to documentation
- [ ] Emergency contacts documented
- [ ] Rollback procedure documented

## Post-Deployment

- [ ] Initial data loaded (locations, users, etc.)
- [ ] All users can log in
- [ ] System tested with real workflows
- [ ] Performance monitored
- [ ] Error logs reviewed
- [ ] Team notified of deployment

## Maintenance Schedule

- [ ] Regular security updates scheduled
- [ ] Database backups automated
- [ ] Log rotation configured
- [ ] Monitoring alerts configured
- [ ] Review schedule established

## Support

- [ ] Support contact information documented
- [ ] Issue reporting process established
- [ ] Maintenance window scheduled

---

**Note**: This checklist should be customized based on your specific deployment environment and requirements.

