from django.urls import path
from . import views

app_name = 'posts'

urlpatterns = [
    path('feed/', views.feed_view, name='feed'),
    path('create/', views.post_create_view, name='post_create'),
    path('<int:pk>/', views.post_detail_view, name='post_detail'),
    path('<int:pk>/edit/', views.post_edit_view, name='post_edit'),
    path('<int:pk>/delete/', views.post_delete_view, name='post_delete'),
    path('<int:pk>/like/', views.toggle_like_view, name='toggle_like'),
    path('<int:post_id>/comment/', views.comment_create_view, name='comment_create'),
    path('comment/<int:pk>/edit/', views.comment_edit_view, name='comment_edit'),
    path('comment/<int:pk>/delete/', views.comment_delete_view, name='comment_delete'),
]
