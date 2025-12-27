# IRONDO RWANDA - Community Patrol Management System

A comprehensive Django-based system for digitizing real Irondo community patrol operations in Rwanda. The system provides both USSD interface for basic phones and a web dashboard for leaders.

## Features

- **USSD Interface**: Accessible via basic phones for all Irondo members
- **Web Dashboard**: Modern interface for Village, Cell, Sector, and District Leaders
- **Role-Based Access Control**: Strict permissions based on user roles
- **Patrol Management**: Create, assign, and track patrols
- **Attendance Tracking**: Shift Leaders mark attendance for all members
- **Report Escalation**: Reports flow through Village → Cell → Sector → District
- **Audit Logging**: Complete audit trail for all system actions

## System Architecture

### Roles & Responsibilities

1. **Irondo Member**: View upcoming patrols and attendance history (USSD)
2. **Shift Leader**: Mark attendance and submit patrol reports (USSD + Web)
3. **Village Leader**: Create patrols, assign shift leaders, view reports (USSD + Web)
4. **Cell/Sector/District Leaders**: Review and approve reports (Web)

### Administrative Hierarchy

- District → Sector → Cell → Village
- Each level can view and approve reports from lower levels

## Installation

### Prerequisites

- Python 3.8+
- pip
- Virtual environment (recommended)

### Setup Steps

1. **Clone or navigate to the project directory**
   ```bash
   cd irondo_rwanda
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On Linux/Mac:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create environment file**
   ```bash
   # Copy .env.example to .env and configure
   # For development, you can skip this step
   ```

5. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run development server**
   ```bash
   python manage.py runserver
   ```

8. **Access the application**
   - Web Dashboard: http://127.0.0.1:8000/dashboard/
   - Admin Panel: http://127.0.0.1:8000/admin/
   - USSD Endpoint: http://127.0.0.1:8000/ussd/

## Initial Setup

### 1. Create Administrative Locations

1. Log into Django Admin
2. Navigate to Core → Locations
3. Create locations in hierarchy:
   - Create District first (no parent)
   - Create Sector (parent = District)
   - Create Cell (parent = Sector)
   - Create Village (parent = Cell)

### 2. Create Patrol Sites

1. Navigate to Core → Patrol Sites
2. Create patrol sites for each village

### 3. Create Users

1. Navigate to Core → Users
2. Create users with appropriate roles:
   - **Members**: role = "Irondo Member"
   - **Shift Leaders**: role = "Shift Leader"
   - **Village Leaders**: role = "Village Leader"
   - **Cell/Sector/District Leaders**: respective roles
3. Assign location to each user
4. Set phone numbers (format: +250XXXXXXXXX)

## Usage Guide

### Village Leader Workflow

1. **Create Patrol**
   - Dashboard → Create New Patrol
   - Select site, date, time, and members
   - Save patrol

2. **Assign Shift Leader**
   - View patrol details
   - Click "Assign Shift Leader"
   - Select shift leader from list

3. **View Reports**
   - Dashboard → Reports
   - Review submitted reports
   - Approve or return reports

### Shift Leader Workflow

1. **Mark Attendance**
   - Dashboard → My Patrols
   - Select patrol
   - Click "Mark Attendance"
   - Mark each member as Present/Absent/Late/Excused
   - Save attendance

2. **Submit Report**
   - After marking attendance
   - Click "Submit Report"
   - Enter observations, incidents, actions taken
   - Submit report

### Higher Level Leaders Workflow

1. **Review Reports**
   - Dashboard → Reports
   - View reports at your level
   - Review details

2. **Approve or Return**
   - Click "Approve" to escalate to next level
   - Click "Return" to send back for correction
   - Add comments when returning

### USSD Usage

1. Dial USSD code (configure with your telecom provider)
2. Enter phone number
3. Navigate menus based on role:
   - **Village Leader**: Create patrols, assign leaders, view reports
   - **Shift Leader**: Mark attendance, submit reports
   - **Member**: View upcoming patrols, attendance history

## USSD Integration

The USSD endpoint expects POST requests with:
- `phoneNumber`: User's phone number
- `sessionId`: USSD session ID
- `text`: User input (menu selections separated by *)

Example USSD gateway configuration:
```
Endpoint: http://your-domain.com/ussd/
Method: POST
Parameters: phoneNumber, sessionId, text
```

## API Endpoints

REST API available at `/api/`:
- `/api/locations/` - Location hierarchy
- `/api/patrols/` - Patrol management
- `/api/attendance/` - Attendance records
- `/api/reports/` - Patrol reports

## Deployment

For production deployment, see [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions.

### Quick Deployment Steps

1. **Configure Environment**:
   ```bash
   cp env.example .env
   # Edit .env with production settings
   ```

2. **Set Environment**:
   ```bash
   export DJANGO_ENV=production
   # Or add to .env: DJANGO_ENV=production
   ```

3. **Run Deployment Script**:
   ```bash
   chmod +x deploy.sh
   ./deploy.sh
   ```

4. **Start Services**:
   ```bash
   # Using systemd
   sudo systemctl start irondo
   
   # Or using Docker
   docker-compose up -d
   ```

### Health Check

The application includes a health check endpoint:
- URL: `/health/`
- Returns: JSON with status, database, and cache health

## Security Considerations

1. **Production Settings**:
   - Set `DEBUG = False` in `.env`
   - Configure `ALLOWED_HOSTS`
   - Use strong `SECRET_KEY`
   - Enable HTTPS
   - See `DEPLOYMENT.md` for full security checklist

2. **Database**:
   - Use PostgreSQL for production
   - Configure proper backups (see `backup_db.sh`)

3. **Permissions**:
   - All actions are logged in AuditLog
   - Role-based access strictly enforced

4. **Environment Variables**:
   - Never commit `.env` file
   - Use `env.example` as template
   - Rotate secrets regularly

## Project Structure

```
irondo_rwanda/
├── core/              # Core models, permissions, serializers
├── ussd/              # USSD interface handlers
├── dashboard/         # Web dashboard views and templates
├── templates/        # HTML templates
├── static/           # CSS, JavaScript, images
├── irondo_rwanda/    # Django project settings
└── manage.py         # Django management script
```

## Development

### Running Tests
```bash
python manage.py test
```

### Creating Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Collecting Static Files
```bash
python manage.py collectstatic
```

## Support

For issues or questions, please contact the development team.

## License

Copyright © 2024 IRONDO RWANDA. All rights reserved.

