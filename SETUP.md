# IRONDO RWANDA - Quick Setup Guide

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

3. **Create Superuser**
   ```bash
   python manage.py createsuperuser
   ```

4. **Run Server**
   ```bash
   python manage.py runserver
   ```

## Initial Data Setup

### Step 1: Create Administrative Hierarchy

1. Login to Admin: http://127.0.0.1:8000/admin/
2. Go to **Core → Locations**
3. Create locations in this order:

   **District** (no parent):
   - Name: "Kigali District"
   - Level: "District"
   - Code: "DIST001"
   - Parent: (leave blank)

   **Sector** (parent = District):
   - Name: "Nyarugenge Sector"
   - Level: "Sector"
   - Code: "SEC001"
   - Parent: "Kigali District"

   **Cell** (parent = Sector):
   - Name: "Cell 1"
   - Level: "Cell"
   - Code: "CELL001"
   - Parent: "Nyarugenge Sector"

   **Village** (parent = Cell):
   - Name: "Village A"
   - Level: "Village"
   - Code: "VIL001"
   - Parent: "Cell 1"

### Step 2: Create Patrol Sites

1. Go to **Core → Patrol Sites**
2. Create sites for each village:
   - Name: "Site 1"
   - Village: Select the village
   - Description: (optional)

### Step 3: Create Users

1. Go to **Core → Users**
2. Create users with different roles:

   **Village Leader:**
   - Username: "village_leader1"
   - Phone: "+250788123456"
   - Role: "Village Leader"
   - Location: Select the village
   - Set password

   **Shift Leader:**
   - Username: "shift_leader1"
   - Phone: "+250788123457"
   - Role: "Shift Leader"
   - Location: Select the village
   - Set password

   **Members:**
   - Username: "member1", "member2", etc.
   - Phone: "+250788123458", etc.
   - Role: "Irondo Member"
   - Location: Select the village
   - Set password

   **Higher Level Leaders** (optional):
   - Create Cell Leader, Sector Leader, District Leader
   - Assign appropriate locations

## Testing the System

### Test Village Leader Workflow

1. Login as Village Leader
2. Go to Dashboard → Create New Patrol
3. Fill in:
   - Site: Select a site
   - Date: Future date
   - Start/End Time
   - Members: Select multiple members
4. Save patrol
5. View patrol → Assign Shift Leader
6. Select a shift leader

### Test Shift Leader Workflow

1. Login as Shift Leader
2. Go to Dashboard → My Patrols
3. Select an assigned patrol
4. Click "Mark Attendance"
5. Mark each member's status
6. Save attendance
7. Click "Submit Report"
8. Fill in observations, incidents, actions
9. Submit report

### Test Report Escalation

1. Login as Village Leader
2. View Reports → Select a submitted report
3. Review and approve (if needed)
4. Login as Cell Leader
5. View Reports → Approve to escalate to Sector
6. Continue up the hierarchy

## USSD Testing

To test USSD, you'll need to configure a USSD gateway. For local testing:

1. Use a tool like Postman or curl
2. POST to: http://127.0.0.1:8000/ussd/
3. Parameters:
   - `phoneNumber`: User's phone number (e.g., "+250788123456")
   - `sessionId`: Any unique ID (e.g., "test123")
   - `text`: Menu selections (e.g., "1" for first option, "1*2" for nested)

Example curl command:
```bash
curl -X POST http://127.0.0.1:8000/ussd/ \
  -d "phoneNumber=+250788123456" \
  -d "sessionId=test123" \
  -d "text=1"
```

## Production Deployment

1. Set environment variables:
   - `DEBUG=False`
   - `SECRET_KEY=<strong-secret-key>`
   - `ALLOWED_HOSTS=your-domain.com`

2. Use PostgreSQL:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.postgresql',
           'NAME': 'irondo_db',
           'USER': 'db_user',
           'PASSWORD': 'db_password',
           'HOST': 'localhost',
           'PORT': '5432',
       }
   }
   ```

3. Collect static files:
   ```bash
   python manage.py collectstatic
   ```

4. Configure USSD gateway to point to your server

5. Set up SSL/HTTPS for security

## Troubleshooting

**Issue**: Users can't login
- Check user is_active status
- Verify password is set correctly

**Issue**: USSD not working
- Check phone number format (+250XXXXXXXXX)
- Verify user exists with that phone number
- Check user role and permissions

**Issue**: Reports not escalating
- Verify location hierarchy is correct
- Check user roles match their locations
- Verify report status and current_level

**Issue**: Attendance can't be marked
- Verify Shift Leader is assigned to patrol
- Check patrol status (should be scheduled or in_progress)
- Verify members are assigned to patrol

