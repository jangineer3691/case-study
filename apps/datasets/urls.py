from django.urls import path
from .views import DatasetListView, DatasetDetailView, DatasetFileView

urlpatterns = [
    path('', DatasetListView.as_view(), name='dataset-list'),
    path('<int:pk>/', DatasetDetailView.as_view(), name='dataset-detail'),
    path('<int:pk>/file/', DatasetFileView.as_view(), name='dataset-file'),
]