# IRONDO RWANDA - Deployment Guide

This guide covers deploying the IRONDO RWANDA application to a production environment.

## Prerequisites

- Python 3.8 or higher
- PostgreSQL 12 or higher
- Nginx (for reverse proxy)
- SSL certificate (Let's Encrypt recommended)
- Domain name configured
- Docker Engine and the Docker Compose plugin (for the container deployment below)

## Docker deployment

The production image runs Django with Gunicorn as a non-root user. Compose starts
PostgreSQL and the application; static files are served by WhiteNoise. Terminate
HTTPS at a managed ingress or a host-level reverse proxy, forward the original
`Host` and `X-Forwarded-Proto` headers, and proxy requests to `127.0.0.1:8000`.

1. Copy `.env.docker.example` to `.env`. Set a unique `SECRET_KEY`, a strong
   `DB_PASSWORD`, your public hostname in `ALLOWED_HOSTS`, and its HTTPS origin
   in `CSRF_TRUSTED_ORIGINS`. Keep `.env` out of source control.
2. Build the image and start PostgreSQL:

   ```sh
   docker compose build
   docker compose up -d db
   ```

3. Apply database migrations, then start the application:

   ```sh
   docker compose run --rm web python manage.py migrate --noinput
   docker compose up -d web
   docker compose ps
   ```

   The application listens on `127.0.0.1:8000` by default. Change `APP_PORT`
   in `.env` if the host reverse proxy uses a different local port. The
   `/health/` endpoint is used by the container health check.

The PostgreSQL data is stored in the `postgres_data` volume and uploaded media
in `media_data`. Back up these volumes as part of your deployment operations.
After deploying a new image, run the migration command above before starting
the updated application. To inspect logs, use `docker compose logs -f web`.

## Quick Start

### 1. Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3 python3-pip python3-venv postgresql postgresql-contrib nginx -y

# Install SSL certificate (Let's Encrypt)
sudo apt install certbot python3-certbot-nginx -y
```

### 2. Database Setup

```bash
# Create PostgreSQL database and user
sudo -u postgres psql
```

In PostgreSQL:
```sql
CREATE DATABASE irondo_rwanda;
CREATE USER irondo_user WITH PASSWORD 'your_secure_password';
ALTER ROLE irondo_user SET client_encoding TO 'utf8';
ALTER ROLE irondo_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE irondo_user SET timezone TO 'Africa/Kigali';
GRANT ALL PRIVILEGES ON DATABASE irondo_rwanda TO irondo_user;
\q
```

### 3. Application Setup

```bash
# Clone or upload your application
cd /var/www/
git clone <your-repo> irondo_rwanda
cd irondo_rwanda

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create environment file
cp env.example .env
nano .env  # Edit with your production settings
```

### 4. Environment Configuration

Edit `.env` file with production settings:

```env
SECRET_KEY=your-very-secure-secret-key-here
DEBUG=False
DJANGO_ENV=production
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

DB_ENGINE=django.db.backends.postgresql
DB_NAME=irondo_rwanda
DB_USER=irondo_user
DB_PASSWORD=your_secure_password
DB_HOST=localhost
DB_PORT=5432

CORS_ALLOWED_ORIGINS=https://yourdomain.com
CORS_ALLOW_CREDENTIALS=True

SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_HSTS_SECONDS=31536000
CSRF_TRUSTED_ORIGINS=https://yourdomain.com

EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@irondo-rwanda.com
```

### 5. Database Migrations

```bash
# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic --noinput
```

### 6. Gunicorn Setup

```bash
# Test Gunicorn
gunicorn --config gunicorn_config.py irondo_rwanda.wsgi:application

# Create systemd service
sudo cp systemd/irondo.service.example /etc/systemd/system/irondo.service
sudo nano /etc/systemd/system/irondo.service  # Edit paths

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable irondo
sudo systemctl start irondo
sudo systemctl status irondo
```

### 7. Nginx Configuration

```bash
# Copy nginx configuration
sudo cp nginx.conf.example /etc/nginx/sites-available/irondo_rwanda
sudo nano /etc/nginx/sites-available/irondo_rwanda  # Edit paths and domain

# Enable site
sudo ln -s /etc/nginx/sites-available/irondo_rwanda /etc/nginx/sites-enabled/
sudo nginx -t  # Test configuration
sudo systemctl reload nginx
```

### 8. SSL Certificate

```bash
# Obtain SSL certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal (already configured by certbot)
sudo certbot renew --dry-run
```

## Maintenance

### Updating the Application

```bash
cd /var/www/irondo_rwanda
source venv/bin/activate
git pull  # or upload new files
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart irondo
```

### Database Backup

```bash
# Create backup script
cat > backup_db.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/var/backups/irondo"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR
pg_dump -U irondo_user irondo_rwanda > $BACKUP_DIR/irondo_$DATE.sql
# Keep only last 7 days
find $BACKUP_DIR -name "irondo_*.sql" -mtime +7 -delete
EOF

chmod +x backup_db.sh

# Add to crontab (daily at 2 AM)
crontab -e
# Add: 0 2 * * * /var/www/irondo_rwanda/backup_db.sh
```

### Monitoring

- Health check endpoint: `https://yourdomain.com/health/`
- Check logs: `sudo journalctl -u irondo -f`
- Nginx logs: `/var/log/nginx/irondo_*.log`
- Application logs: `/var/www/irondo_rwanda/logs/irondo.log`

### Troubleshooting

1. **502 Bad Gateway**: Check if Gunicorn is running (`sudo systemctl status irondo`)
2. **Static files not loading**: Run `python manage.py collectstatic`
3. **Database connection errors**: Verify PostgreSQL is running and credentials are correct
4. **Permission errors**: Check file ownership (`sudo chown -R www-data:www-data /var/www/irondo_rwanda`)

## Security Checklist

- [ ] Change default SECRET_KEY
- [ ] Set DEBUG=False
- [ ] Configure ALLOWED_HOSTS
- [ ] Enable SSL/HTTPS
- [ ] Configure CORS properly
- [ ] Set up firewall (UFW)
- [ ] Regular security updates
- [ ] Database backups
- [ ] Strong database passwords
- [ ] Limit SSH access
- [ ] Enable fail2ban

## Performance Optimization

1. **Enable caching** (Redis recommended)
2. **Use CDN** for static files
3. **Database indexing** (already configured)
4. **Gunicorn workers** (auto-configured based on CPU)
5. **Nginx caching** for static assets

## Support

For issues or questions, contact the development team.

