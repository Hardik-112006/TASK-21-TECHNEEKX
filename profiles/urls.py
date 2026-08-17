from django.urls import path
from . import views

app_name = 'profiles'

urlpatterns = [
    path('me/', views.my_profile_view, name='my_profile'),
    path('edit/', views.profile_edit_view, name='profile_edit'),
    path('experience/add/', views.experience_create_view, name='experience_add'),
    path('experience/<int:pk>/edit/', views.experience_edit_view, name='experience_edit'),
    path('experience/<int:pk>/delete/', views.experience_delete_view, name='experience_delete'),
    path('education/add/', views.education_create_view, name='education_add'),
    path('education/<int:pk>/edit/', views.education_edit_view, name='education_edit'),
    path('education/<int:pk>/delete/', views.education_delete_view, name='education_delete'),
    path('skill/add/', views.skill_add_view, name='skill_add'),
    path('skill/<int:pk>/delete/', views.skill_delete_view, name='skill_delete'),
    path('<str:username>/', views.profile_detail_view, name='profile_detail'),
]
