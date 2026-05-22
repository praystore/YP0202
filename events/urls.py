from django.urls import path
from . import views

app_name = 'events'

urlpatterns = [
    path('', views.event_list, name='event_list'),
    path('<int:pk>/', views.event_detail, name='event_detail'),
    path('<int:pk>/register/', views.register_for_event, name='register_for_event'),
    path('<int:pk>/cancel/', views.cancel_registration, name='cancel_registration'),
    path('my-registrations/', views.my_registrations, name='my_registrations'),

    # Админские URL
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/events/', views.admin_event_list, name='admin_event_list'),
    path('admin/events/create/', views.admin_event_create, name='admin_event_create'),
    path('admin/events/<int:pk>/edit/', views.admin_event_edit, name='admin_event_edit'),
    path('admin/events/<int:pk>/delete/', views.admin_event_delete, name='admin_event_delete'),
    path('admin/participants/', views.admin_participants_list, name='admin_participants_list'),
    path('admin/participants/event/<int:event_pk>/', views.admin_participants_list, name='admin_event_participants'),
]