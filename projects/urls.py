from django.urls import path
from . import views

app_name = 'projects'

urlpatterns = [
    path('', views.ProjectListView.as_view(), name='list'),
    path('create/', views.ProjectCreateView.as_view(), name='create'),
    path('<int:pk>/', views.ProjectDetailView.as_view(), name='detail'),
    path('<int:pk>/update/', views.ProjectUpdateView.as_view(), name='update'),
    path('<int:pk>/delete/', views.ProjectDeleteView.as_view(), name='delete'),
    path('<int:project_pk>/task/create/', views.TaskCreateView.as_view(), name='task_create'),
    path('task/<int:pk>/update/', views.task_update, name='task_update'),
    path('notifications/', views.notifications_list, name='notifications'),
    path('notification/<int:pk>/read/', views.notification_read, name='notification_read'),
    path('notification/read-all/', views.notification_read_all, name='notification_read_all'),
    path('register/', views.register, name='register'),
]