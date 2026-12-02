from django.urls import path

from .views import TermListView, TermDetailView, term_create, term_update, term_delete

app_name = 'terms'

urlpatterns = [
    path('', TermListView.as_view(), name='list'),
    path("create/", term_create, name="create"),
    path('<int:pk>/', TermDetailView.as_view(), name='detail'),
    path("<int:pk>/update/", term_update, name="update"),
    path("<int:pk>/delete/", term_delete, name="delete"),
] 