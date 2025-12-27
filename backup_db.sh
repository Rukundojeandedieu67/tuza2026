#!/bin/bash
# Database backup script for IRONDO RWANDA
# Run this script via cron for automated backups

set -e

# Configuration
BACKUP_DIR="/var/backups/irondo"
DATE=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=7

# Database configuration (from .env or set here)
DB_NAME="${DB_NAME:-irondo_rwanda}"
DB_USER="${DB_USER:-irondo_user}"
DB_HOST="${DB_HOST:-localhost}"

# Create backup directory if it doesn't exist
mkdir -p "$BACKUP_DIR"

# Create backup
echo "Creating database backup..."
if [ -f .env ]; then
    source .env
    export PGPASSWORD="$DB_PASSWORD"
    pg_dump -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" > "$BACKUP_DIR/irondo_$DATE.sql"
    unset PGPASSWORD
else
    echo "Error: .env file not found. Please configure database credentials."
    exit 1
fi

# Compress backup
gzip "$BACKUP_DIR/irondo_$DATE.sql"

echo "Backup created: $BACKUP_DIR/irondo_$DATE.sql.gz"

# Remove old backups (older than retention days)
find "$BACKUP_DIR" -name "irondo_*.sql.gz" -mtime +$RETENTION_DAYS -delete

echo "Backup completed successfully. Old backups cleaned."

