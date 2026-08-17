from django.urls import path
from . import views

app_name = 'network'

urlpatterns = [
    path('', views.network_dashboard_view, name='dashboard'),
    path('follow/<str:username>/', views.follow_user_view, name='follow'),
    path('unfollow/<str:username>/', views.unfollow_user_view, name='unfollow'),
    path('connect/<str:username>/', views.send_connection_request_view, name='connect'),
    path('accept/<int:pk>/', views.accept_connection_request_view, name='accept_request'),
    path('reject/<int:pk>/', views.reject_connection_request_view, name='reject_request'),
    path('cancel/<int:pk>/', views.cancel_connection_request_view, name='cancel_request'),
    path('remove/<str:username>/', views.remove_connection_view, name='remove_connection'),
    path('<str:username>/followers/', views.followers_list_view, name='user_followers'),
    path('<str:username>/following/', views.following_list_view, name='user_following'),
]
