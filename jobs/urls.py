from django.urls import path
from . import views

app_name = 'jobs'

urlpatterns = [
    path('', views.job_list_view, name='job_list'),
    path('create/', views.job_create_view, name='job_create'),
    path('<int:pk>/', views.job_detail_view, name='job_detail'),
    path('<int:pk>/edit/', views.job_edit_view, name='job_edit'),
    path('<int:pk>/close/', views.job_close_view, name='job_close'),
    path('<int:pk>/apply/', views.job_apply_view, name='job_apply'),
    path('my-applications/', views.my_applications_view, name='my_applications'),
    path('<int:pk>/applications/', views.job_applicants_view, name='job_applicants'),
    path('application/<int:pk>/status/', views.update_application_status_view, name='update_application_status'),
]
