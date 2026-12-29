from django.urls import path
from .views import DatasetListView, DatasetDetailView, DatasetFileView, DatasetDataView, DatasetDefaultView, load_dataset, validate_dataset

app_name = 'datasets'
urlpatterns = [
    path('', DatasetListView.as_view(), name='list'),
    path('<int:pk>/', DatasetDetailView.as_view(), name='detail'),
    path('<int:pk>/file/', DatasetFileView.as_view(), name='file'),
    path('<int:pk>/data/', DatasetDataView.as_view(), name='data'),
    path('default/', DatasetDefaultView.as_view(), name='default'),
    # urls.py
    path("dataset/load/", load_dataset, name="load"),
    path("dataset/validate/", validate_dataset, name="validate"),
]