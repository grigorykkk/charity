from django.conf import settings
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('homepage.urls')),
    path('events/', include('events.urls')),
    path('registrations/', include('registrations.urls')),
]

handler404 = 'homepage.views.page_not_found'


if settings.DEBUG_TOOLBAR_ENABLED:
    urlpatterns += [path('__debug__/', include('debug_toolbar.urls'))]
