from django.urls import path

from .views import TaskListView, TaskDetailView, task_move, task_create, task_update, task_delete, task_pause

app_name = "tasks"

urlpatterns = [
    path('', TaskListView.as_view(), name='list'),
    path("move/", task_move, name="move"),
    path("create/", task_create, name="create"),
    path('<int:pk>/', TaskDetailView.as_view(), name='detail'),
    path("<int:pk>/update/", task_update, name="update"),
    path("<int:pk>/delete/", task_delete, name="delete"),
    path("<int:pk>/pause/", task_pause, name="pause"),

] 