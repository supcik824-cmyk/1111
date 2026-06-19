from django.contrib import admin
from django.urls import path, include
from projects import views

urlpatterns = [
    path('', views.home, name='home'),
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')),
    path('projects/', include('projects.urls')),
    path('register/', views.register, name='register'),
]