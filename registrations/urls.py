from django.urls import path
from . import views

app_name = 'registrations'

urlpatterns = [
    path('', views.registration_list, name='registrations'),
    path('create/', views.registration_form, name='create'),
    path('statistics/', views.statistics, name='statistics'),
    path('<int:reg_id>/', views.registration_detail, name='detail'),
    path('<int:reg_id>/edit/', views.registration_form, name='edit'),
    path('<int:reg_id>/cancel/', views.registration_cancel, name='cancel'),
]
