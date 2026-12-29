from django.views.generic import View, DetailView, ListView
from .models import Document


from django.views.decorators.http import require_POST, require_GET
from django.shortcuts import redirect, render
from django.urls import reverse

from django.contrib import messages

from .forms import UploadForm, FilterFormatForm, FilterKindForm, DocumentForm
from core.views.mixins import PageMixIn



# views.py
from pathlib import PurePosixPath

from django.http import FileResponse, Http404
from django.views.generic.detail import SingleObjectMixin
from pathlib import Path
from datetime import datetime
from django.utils.functional import cached_property

from .services import DocumentReader
from pprint import pprint as pp


from django.utils.http import url_has_allowed_host_and_scheme

class DocumentMixin(PageMixIn):
    color = 80
    icon = "folder"
    title = "Archive"
    title = "Documents"
    model = Document


def _back(request, fallback, **kwargs):
    nxt = request.POST.get("next")
    if nxt and url_has_allowed_host_and_scheme(nxt, request.get_host()):
        return redirect(nxt)
    return redirect(fallback, **kwargs)


# ---- Action endpoints (POST only) ----



@require_POST
def document_upload(request):
    # Handle the document upload logic here
    if request.method == "POST":
        form = UploadForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save()
            messages.success(request, f"Document uploaded (id={doc.pk}).")
        else:
            messages.error(request, "Upload failed. Please fix form errors.")
    return redirect("documents:list")

@require_POST
def document_delete(request, pk):
    # Handle the document delete logic here
    document = Document.objects.filter(pk=pk).first()
    if document:
        document.delete()
        messages.success(request, "Document deleted successfully.")
    else:
        messages.error(request, "Document not found.")
    return redirect("documents:list")  # Redirect to the document list view after deletion

@require_POST
def document_update(request, pk):
    # Handle the document update logic here
    document = Document.objects.filter(pk=pk).first()
    if not document:
        messages.error(request, "Document not found.")
        return redirect("documents:list")

    form = DocumentForm(request.POST, instance=document)
    if form.is_valid():
        form.save()
        messages.success(request, "Document updated successfully.")
        return redirect("documents:detail", pk=pk)
    else:
        messages.error(request, "Update failed. Please fix form errors.")
        return redirect("documents:detail", pk=pk)
    
class DocumentListView(DocumentMixin, ListView):
    template_name = "grid.html"
    page_title = "Documents"


    def search_query(self):
        return self.request.GET.get("q", "")

    @cached_property
    def filters(self):
        return {
            "kind": FilterKindForm(self.request.GET),
            "format": FilterFormatForm(self.request.GET),
        }

    def get_queryset(self):
        queryset = super().get_queryset()
        kind_form = self.filters["kind"]
        format_form = self.filters["format"]
        search_query = self.search_query()

        # Validate both forms so their errors are available in the template.
        kind_valid = kind_form.is_valid()
        format_valid = format_form.is_valid()
        if not kind_valid or not format_valid:
            return queryset.none()

        kind = kind_form.cleaned_data["category"]
        file_format = format_form.cleaned_data["type"]

        if kind != "":
            queryset = queryset.filter(kind=kind)
        if file_format != "":
            queryset = queryset.filter(format=file_format)
        if search_query:
            queryset = queryset.filter(name__icontains=search_query)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["upload_url"] = reverse("documents:upload")
        context["color"] = self.color
        context["icon"] = self.icon
        context["title"] = self.title
        context["filters"] = self.filters
        context["form"] = UploadForm()
        
        return context

class DocumentDetailView(DocumentMixin, DetailView):
    template_name = "detail.html"
    subtitle = "Document Detail"


    def get_meta_data(self):
        """
        Returns a dictionary containing the metadata of the document.
        """
        p = Path(self.object.file.path)
        meta = {
            "filename": p.name,
            "extension": p.suffix.lower(),
            "size_bytes": p.stat().st_size,
            "size_kb": round(p.stat().st_size / 1024, 2),
            "created_at": datetime.fromtimestamp(p.stat().st_ctime),
            "modified_at": datetime.fromtimestamp(p.stat().st_mtime),
            "columns_count": len(DocumentReader.read_csv(self.object).columns) if self.object.format == 'csv' else None,
            "rows_count": len(DocumentReader.read_csv(self.object)) if self.object.format == 'csv' else None,
            #"encoding": DocumentReader.detect_encoding(self.object) if self.object.file_format == 'csv' else None,
        }
        return meta

    


    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["color"] = self.color
        context["icon"] = self.icon
        context["title"] = self.title
        context["subtitle"] = self.subtitle
        context["form"] = DocumentForm(instance=self.get_object())
        context["meta"] = self.get_meta_data()

        pp(context['meta'])
        return context


class DocumentDownloadView(DocumentMixin, SingleObjectMixin, View):


    def get(self, request, *args, **kwargs):
        document = self.get_object()

        if not document.file:
            raise Http404("This document has no file.")

        try:
            file = document.file.open("rb")
        except FileNotFoundError:
            raise Http404("The document file could not be found.")

        return FileResponse(
            file,
            as_attachment=True,
            filename=PurePosixPath(document.file.name).name,
        )