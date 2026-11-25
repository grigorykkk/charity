from django.urls import path
from . import views

app_name = 'events'

urlpatterns = [
    path('', views.event_list, name='list'),
    path('create/', views.event_create, name='create'),
    path('available/', views.available_events, name='available'),
    path('<int:event_id>/', views.event_detail, name='detail'),
    path('detail/<slug:slug>/', views.event_detail, name='slug_detail'),
    path('detail/<str:slug>/', views.legacy_event_detail),
]
