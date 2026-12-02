from django.urls import reverse
from django.views.generic import ListView, DetailView
from string import ascii_uppercase
from pprint import pp

from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Term
from .forms import TermForm
from core.views.mixins import PageMixIn

class TermMixin(PageMixIn):
    model = Term
    color = 0
    title = "Terms"
    subtitle = "Terminology"


# Create your views here.
def _back(request, fallback, **kwargs):
    nxt = request.POST.get("next")
    if nxt and url_has_allowed_host_and_scheme(nxt, request.get_host()):
        return redirect(nxt)
    return redirect(fallback, **kwargs)


# ---- Action endpoints (POST only) ----

@require_POST
def term_create(request):
    form = TermForm(request.POST, request.FILES)
    if form.is_valid():
        form.save()
        messages.success(request, "Term created.")
    else:
        messages.error(request, "Please fix form errors.")
    return _back(request, "terms:list")


@require_POST
def term_update(request, pk):
    term = get_object_or_404(Term, pk=pk)
    form = TermForm(request.POST, request.FILES, instance=term)
    if form.is_valid():
        form.save()
        messages.success(request, "Term updated.")
    else:
        messages.error(request, "Please fix form errors.")
    return _back(request, "terms:detail", pk=pk)


@require_POST
def term_delete(request, pk):
    get_object_or_404(Term, pk=pk).delete()
    messages.success(request, "Term deleted.")
    return redirect("terms:list")


class TermListView(TermMixin, ListView):
    template_name = "list.html"
    context_object_name = "terms"
    
    def get_create_url(self):
        return reverse('terms:create')

    def get_queryset(self):
        queryset = super().get_queryset()
        initial = self.request.GET.get("initial", "").upper()
        query = self.request.GET.get("q", "").strip()

        if initial:
            if initial not in ascii_uppercase or len(initial) != 1:
                return queryset.none()
            queryset = queryset.filter(name__istartswith=initial)
        if query:
            queryset = queryset.filter(name__icontains=query)
        return queryset
    
    # def get_queryset(self):
    #     qs = super().get_queryset().order_by("name")
    #     query = self.request.GET.get("q", "").strip()
    #     return qs.filter(name__icontains=query) if query else qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        count = len(context["terms"])
        context.update(
            query=self.request.GET.get("q", ""),
            title=self.title,
            subtitle=self.subtitle,
            plural=self.model._meta.verbose_name_plural.capitalize(),
            count=count,
            empty=count == 0,
            single=count == 1,
            multiple=count > 1,
            form=TermForm(),
            term_form=TermForm(),
            create_url=self.get_create_url(),
            alphabet=ascii_uppercase,
            selected_initial=self.request.GET.get("initial", "").upper()
        )
        return context


class TermDetailView(TermMixin, DetailView):
    template_name = "detail.html"
    context_object_name = "term"
    subtitle = "Term"
    
    
    
    def get_details(self):
        exclude = {'id', 'created_at', 'updated_at', 'published_at', 'icon'}
        details = {}
        for field in self.object._meta.fields:
            if field.name not in exclude:
                details[field.verbose_name] = getattr(self.object, field.name)
        return details
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            title=self.title,
            subtitle=self.subtitle,
            details=self.get_details(),
            form=TermForm(instance=self.object),
            term_form=TermForm(instance=self.object),
        )       
        pp(context)
        return context