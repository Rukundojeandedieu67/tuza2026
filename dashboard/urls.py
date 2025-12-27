from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard_home, name='dashboard_home'),
    path('login/', auth_views.LoginView.as_view(template_name='dashboard/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Patrols
    path('patrols/', views.patrol_list, name='patrol_list'),
    path('patrols/create/', views.patrol_create, name='patrol_create'),
    path('patrols/<int:pk>/', views.patrol_detail, name='patrol_detail'),
    path('patrols/<int:pk>/assign-leader/', views.assign_shift_leader, name='assign_shift_leader'),
    
    # Attendance
    path('attendance/<int:patrol_id>/', views.attendance_view, name='attendance_view'),
    path('attendance/<int:patrol_id>/mark/', views.mark_attendance, name='mark_attendance'),
    
    # Reports
    path('reports/', views.report_list, name='report_list'),
    path('reports/<int:pk>/', views.report_detail, name='report_detail'),
    path('reports/<int:pk>/approve/', views.approve_report, name='approve_report'),
    path('reports/<int:pk>/return/', views.return_report, name='return_report'),
    path('patrols/<int:pk>/submit-report/', views.submit_report, name='submit_report'),
    
    # Analytics
    path('analytics/', views.analytics_view, name='analytics'),
    
    # Audit Logs
    path('audit-logs/', views.audit_logs, name='audit_logs'),
]

