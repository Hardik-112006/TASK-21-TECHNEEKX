from django.urls import path
from . import views

app_name = 'companies'

urlpatterns = [
    path('', views.company_list_view, name='company_list'),
    path('create/', views.company_create_view, name='company_create'),
    path('<int:pk>/', views.company_detail_view, name='company_detail'),
    path('<int:pk>/edit/', views.company_edit_view, name='company_edit'),
]
