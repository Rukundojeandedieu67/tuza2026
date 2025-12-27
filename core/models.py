from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator


class User(AbstractUser):
    """Custom User model with phone number and role"""
    ROLE_CHOICES = [
        ('member', 'Irondo Member'),
        ('shift_leader', 'Shift Leader'),
        ('village_leader', 'Village Leader'),
        ('cell_leader', 'Cell Leader'),
        ('sector_leader', 'Sector Leader'),
        ('district_leader', 'District Leader'),
    ]
    
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+250XXXXXXXXX'. Up to 15 digits allowed."
    )
    
    phone_number = models.CharField(validators=[phone_regex], max_length=17, unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='member')
    location = models.ForeignKey('Location', on_delete=models.SET_NULL, null=True, blank=True, related_name='users')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    class Meta:
        ordering = ['-created_at']


class Location(models.Model):
    """Administrative hierarchy: District → Sector → Cell → Village"""
    LEVEL_CHOICES = [
        ('district', 'District'),
        ('sector', 'Sector'),
        ('cell', 'Cell'),
        ('village', 'Village'),
    ]
    
    LEVEL_PREFIXES = {
        'district': 'D',
        'sector': 'S',
        'cell': 'C',
        'village': 'V',
    }
    
    name = models.CharField(max_length=200)
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    code = models.CharField(max_length=50, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} ({self.get_level_display()})"
    
    def generate_code(self):
        """Generate code based on level and parent"""
        prefix = self.LEVEL_PREFIXES.get(self.level, 'X')
        
        if self.level == 'district':
            # For districts, use prefix + sequential number (D001, D002, etc.)
            last_location = Location.objects.filter(level='district').exclude(code='').order_by('-code').first()
            if last_location and last_location.code:
                try:
                    # Extract number from code (e.g., "D001" -> 1)
                    last_num = int(last_location.code[1:])
                    new_num = last_num + 1
                except (ValueError, IndexError):
                    new_num = 1
            else:
                new_num = 1
            return f"{prefix}{new_num:03d}"
        
        elif self.parent:
            # For sectors, cells, and villages, include parent code
            parent_code = self.parent.code if self.parent.code else ''
            if parent_code:
                # Count siblings with same parent and level
                siblings = Location.objects.filter(
                    level=self.level,
                    parent=self.parent
                ).exclude(pk=self.pk if self.pk else None).exclude(code='').count()
                new_num = siblings + 1
                return f"{parent_code}-{prefix}{new_num:03d}"
            else:
                # If parent has no code yet, generate a simple code
                # This shouldn't happen normally, but handle it gracefully
                siblings = Location.objects.filter(
                    level=self.level,
                    parent=self.parent
                ).exclude(pk=self.pk if self.pk else None).exclude(code='').count()
                new_num = siblings + 1
                return f"{prefix}{new_num:03d}"
        else:
            # Fallback if no parent (shouldn't happen for sectors/cells/villages)
            siblings = Location.objects.filter(
                level=self.level,
                parent__isnull=True
            ).exclude(pk=self.pk if self.pk else None).exclude(code='').count()
            new_num = siblings + 1
            return f"{prefix}{new_num:03d}"
    
    def save(self, *args, **kwargs):
        """Auto-generate code if not provided"""
        if not self.code:
            self.code = self.generate_code()
            # Ensure uniqueness - if code exists, regenerate
            max_attempts = 100
            attempts = 0
            while Location.objects.filter(code=self.code).exclude(pk=self.pk if self.pk else None).exists() and attempts < max_attempts:
                # Extract base and increment
                if '-' in self.code:
                    base_code, suffix = self.code.rsplit('-', 1)
                    try:
                        num = int(suffix[1:]) if len(suffix) > 1 else 1
                        num += 1
                        prefix = self.LEVEL_PREFIXES.get(self.level, 'X')
                        self.code = f"{base_code}-{prefix}{num:03d}"
                    except (ValueError, IndexError):
                        self.code = self.generate_code()
                else:
                    try:
                        num = int(self.code[1:]) if len(self.code) > 1 else 1
                        num += 1
                        prefix = self.LEVEL_PREFIXES.get(self.level, 'X')
                        self.code = f"{prefix}{num:03d}"
                    except (ValueError, IndexError):
                        self.code = self.generate_code()
                attempts += 1
        super().save(*args, **kwargs)
    
    def get_full_path(self):
        """Returns full administrative path"""
        path = [self.name]
        current = self.parent
        while current:
            path.insert(0, current.name)
            current = current.parent
        return ' → '.join(path)
    
    class Meta:
        ordering = ['level', 'name']


class PatrolSite(models.Model):
    """Patrol sites within a village"""
    name = models.CharField(max_length=200)
    village = models.ForeignKey(Location, on_delete=models.CASCADE, limit_choices_to={'level': 'village'}, related_name='patrol_sites')
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} - {self.village.name}"


class Patrol(models.Model):
    """Patrol assignment with date, time, site, and assigned members"""
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    village = models.ForeignKey(Location, on_delete=models.CASCADE, limit_choices_to={'level': 'village'}, related_name='patrols')
    site = models.ForeignKey(PatrolSite, on_delete=models.CASCADE, related_name='patrols')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    shift_leader = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='assigned_patrols', limit_choices_to={'role': 'shift_leader'})
    members = models.ManyToManyField(User, related_name='patrols', limit_choices_to={'role': 'member'})
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_patrols', limit_choices_to={'role': 'village_leader'})
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Patrol at {self.site.name} on {self.date}"
    
    class Meta:
        ordering = ['-date', '-start_time']


class Attendance(models.Model):
    """Attendance record for patrol members"""
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('excused', 'Excused'),
    ]
    
    patrol = models.ForeignKey(Patrol, on_delete=models.CASCADE, related_name='attendances')
    member = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attendances', limit_choices_to={'role': 'member'})
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='present')
    marked_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='marked_attendances', limit_choices_to={'role': 'shift_leader'})
    marked_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['patrol', 'member']
        ordering = ['-marked_at']
    
    def __str__(self):
        return f"{self.member.username} - {self.get_status_display()} at {self.patrol}"


class PatrolReport(models.Model):
    """Patrol report submitted by Shift Leader"""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted to Village'),
        ('approved_village', 'Approved by Village'),
        ('approved_cell', 'Approved by Cell'),
        ('approved_sector', 'Approved by Sector'),
        ('approved_district', 'Approved by District'),
        ('returned', 'Returned for Correction'),
    ]
    
    patrol = models.OneToOneField(Patrol, on_delete=models.CASCADE, related_name='report')
    submitted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='submitted_reports', limit_choices_to={'role': 'shift_leader'})
    observations = models.TextField()
    incidents = models.TextField(blank=True)
    actions_taken = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    current_level = models.CharField(max_length=20, default='village')
    returned_comments = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Report for {self.patrol} - {self.get_status_display()}"
    
    def approve(self, approved_by):
        """Approve report and escalate to next level"""
        level_order = ['village', 'cell', 'sector', 'district']
        try:
            current_index = level_order.index(self.current_level)
            if current_index < len(level_order) - 1:
                self.current_level = level_order[current_index + 1]
                self.status = f'approved_{self.current_level}'
            else:
                self.status = 'approved_district'
        except ValueError:
            pass
        self.save()
        AuditLog.objects.create(
            user=approved_by,
            action='approve_report',
            model_name='PatrolReport',
            object_id=self.id,
            details=f'Approved at {self.current_level} level'
        )
    
    def return_report(self, returned_by, comments):
        """Return report for correction"""
        self.status = 'returned'
        self.current_level = 'village'
        self.returned_comments = comments
        self.save()
        AuditLog.objects.create(
            user=returned_by,
            action='return_report',
            model_name='PatrolReport',
            object_id=self.id,
            details=f'Returned with comments: {comments}'
        )
    
    class Meta:
        ordering = ['-submitted_at']


class AuditLog(models.Model):
    """Audit trail for all system actions"""
    ACTION_CHOICES = [
        ('create_patrol', 'Create Patrol'),
        ('assign_shift_leader', 'Assign Shift Leader'),
        ('mark_attendance', 'Mark Attendance'),
        ('submit_report', 'Submit Report'),
        ('approve_report', 'Approve Report'),
        ('return_report', 'Return Report'),
        ('view_report', 'View Report'),
        ('update_patrol', 'Update Patrol'),
        ('cancel_patrol', 'Cancel Patrol'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='audit_logs')
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    model_name = models.CharField(max_length=100)
    object_id = models.PositiveIntegerField()
    details = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['model_name', 'object_id']),
        ]
    
    def __str__(self):
        return f"{self.user} - {self.get_action_display()} at {self.created_at}"

