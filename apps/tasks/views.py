
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from pprint import pprint as pp

# Create your views here.
from django.views.generic import ListView, DetailView
from django.views.generic.edit import FormMixin
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.contrib import messages
from django.utils.functional import cached_property

from string import ascii_uppercase, ascii_lowercase, ascii_letters


from core.views.mixins import PageMixIn
from django.utils.functional import cached_property
from django.db.models import Q
from .models import Task
from .forms import TaskForm, FilterKindForm, FilterPriorityForm, FilterComplexityForm


class TaskMixin(PageMixIn):
    title = "Tasks"
    color = 90
    icon = "check2-square"
    


def _back(request, fallback, **kwargs):
    nxt = request.POST.get("next")
    if nxt and url_has_allowed_host_and_scheme(nxt, request.get_host()):
        return redirect(nxt)
    return redirect(fallback, **kwargs)


# ---- Action endpoints (POST only) ----

@require_POST
def task_create(request):
    form = TaskForm(request.POST, request.FILES)
    if form.is_valid():
        form.save()
        messages.success(request, "Task created.")
    else:
        messages.error(request, "Please fix form errors.")
    return _back(request, "tasks:list")


@require_POST
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk)
    form = TaskForm(request.POST, request.FILES, instance=task)
    if form.is_valid():
        form.save()
        messages.success(request, "Task updated.")
    else:
        messages.error(request, "Please fix form errors.")
    return _back(request, "tasks:detail", pk=pk)

@require_POST
def task_pause(request, pk):
    task = get_object_or_404(Task, pk=pk)
    task.pause()
    messages.success(request, "Task paused.")
    return _back(request, "tasks:list", pk=pk)

@require_POST
def task_delete(request, pk):
    get_object_or_404(Task, pk=pk).delete()
    messages.success(request, "Task deleted.")
    return redirect("tasks:list")




class TaskListView(TaskMixin, ListView):
    template_name = "tasks.html"
    color=90
    icon="check2-square"
    model = Task
    context_object_name = "tasks"
    form_class = TaskForm
    page_title = "Tasks"

    @cached_property
    def filters(self):
        return {
            "kind": FilterKindForm(self.request.GET),
            "priority": FilterPriorityForm(self.request.GET),
            "complexity": FilterComplexityForm(self.request.GET),
        }

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.query = self.request.GET.get("q", "").strip()

    def get_form(self):
        return self.form_class()

    def get_create_url(self):
        return reverse('tasks:create')

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.query:
            letter = self.query[0]
            if letter not in ascii_letters:
                return queryset.none()
            queryset = queryset.filter(
                name__icontains=letter
                )

        for field, form in self.filters.items():
            if field not in self.request.GET:
                continue
            if not form.is_valid():
                return queryset.none()
            value = form.cleaned_data.get(field)
            if value:
                queryset = queryset.filter(**{field: value})

        return queryset
        

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['create_url'] = self.get_create_url()
        ctx['form'] = self.get_form()
        ctx['filters'] = self.filters
        ctx['page_title'] = self.page_title
        ctx['query'] = self.query
        #pp(ctx)

        return ctx


@login_required
@require_POST
def task_move(request):
    task_id = int(request.POST.get("task_id"))
    new_status = int(request.POST.get("new_status")[0])
    print(f"Moving task {task_id} to new status {new_status}")
    allowed = {choice[0] for choice in Task._meta.get_field("status").choices}
    
    print("task_id:", request.POST.get("task_id"))
    print("new_status:", request.POST.get("new_status"))
    print("raw POST:", dict(request.POST))
    print("allowed:", {c[0] for c in Task._meta.get_field("status").choices})
    if new_status not in allowed:
        return JsonResponse({"ok": False, "error": "Invalid status"}, status=400)
    
    task = get_object_or_404(Task, pk=task_id)
    pp(task.info())
    task.status = new_status
    task.save(update_fields=["status"])

    #messages.success(request, f"Task moved to status {new_status}.")

    return JsonResponse({"ok": True, "task_id": task.id, "new_status": task.status})



class TaskDetailView(TaskMixin, DetailView):
    template_name = "detail.html"
    model = Task
    context_object_name = "task"
    title = "Task Detail"
    color = 90
    icon = "check2-square"
    page_title = "Task Detail"
    form_class = TaskForm


    def get_form(self):
        return self.form_class(instance=self.get_object())

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form'] = self.get_form()
        return ctx