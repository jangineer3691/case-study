from django.urls import path
from .views import FeatureListView, FeatureDetailView, feature_create, feature_update, feature_delete, features_extract

app_name = 'features'
urlpatterns = [
    path('', FeatureListView.as_view(), name='list'),
    path('<int:pk>/', FeatureDetailView.as_view(), name='detail'),
    path('create/', feature_create, name='create'),
    path('<int:pk>/update/', feature_update, name='update'),
    path('<int:pk>/delete/', feature_delete, name='delete'),
    path('extract/', features_extract, name='extract'),
    #path('extract/', FeatureDetailView.as_view(), name='extract')
]