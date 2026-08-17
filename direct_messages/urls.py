from django.urls import path
from . import views

app_name = 'direct_messages'

urlpatterns = [
    path('', views.inbox_view, name='inbox'),
    path('start/', views.start_conversation_view, name='start_conversation'),
    path('<str:username>/', views.conversation_view, name='conversation'),
    path('send/<str:username>/', views.send_message_view, name='send_message'),
]
