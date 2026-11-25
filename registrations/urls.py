from django.urls import path
from . import views

app_name = 'registrations'

urlpatterns = [
    path('', views.registration_list, name='registrations'),
    path('statistics/', views.statistics, name='statistics'),
    path('<int:reg_id>/', views.registration_detail, name='detail'),
]
