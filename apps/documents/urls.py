from django.urls import path

from apps.documents.views import DocumentListView, DocumentDetailView, DocumentDownloadView, document_upload, document_update, document_delete

app_name = "documents"

urlpatterns = [
    path("documents/list/", DocumentListView.as_view(), name="list"),
    path("documents/upload/", document_upload, name="upload"),
    path("documents/<int:pk>/", DocumentDetailView.as_view(), name="detail"),
    path("documents/<int:pk>/download/", DocumentDownloadView.as_view(), name="download"),
    path("documents/<int:pk>/update/", document_update, name="update"),
    path("documents/<int:pk>/delete/", document_delete, name="delete"),
]

