from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from .views import root_redirect, global_search_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', root_redirect, name='root_landing'),
    path('search/', global_search_view, name='global_search'),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('profile/', include('profiles.urls', namespace='profiles')),
    path('network/', include('network.urls', namespace='network')),
    path('posts/', include('posts.urls', namespace='posts')),
    path('companies/', include('companies.urls', namespace='companies')),
    path('jobs/', include('jobs.urls', namespace='jobs')),
    path('messages/', include('direct_messages.urls', namespace='direct_messages')),
    path('notifications/', include('user_notifications.urls', namespace='user_notifications')),
]

handler404 = 'config.views.custom_404_view'
handler403 = 'config.views.custom_403_view'
handler500 = 'config.views.custom_500_view'

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
