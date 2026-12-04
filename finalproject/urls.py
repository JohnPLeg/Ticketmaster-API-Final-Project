from django.contrib import admin
from django.urls import path
from ticketmasterpjt import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('saved/', views.saved_events, name='saved_events'),
    path('saved/add/', views.save_event, name='save_event'),
    path('saved/<int:pk>/edit/', views.edit_event, name='edit_event'),
    path('saved/<int:pk>/delete/', views.delete_event, name='delete_event'),
]
