""""
Kanban component for displaying tasks in a kanban board layout.
WARNING: This component requires the "apps.tasks" app to be installed and the Task model to be available.

Functionality includes categorizing tasks into columns based on their status and displaying them in a visually organized manner.
Drag and drop functionality is supported for moving tasks between columns.
"""


from dataclasses import dataclass
from typing import Callable, Iterable
from django_components import component, register
from ..base import Organism
from django.apps import apps

task_model = None

if apps.is_installed("apps.tasks"):
    try:
        from apps.tasks.models import Task, Status
        task_model = Task
    except ImportError:
        task_model = None

from pprint import pprint

if task_model is None:
    raise ImportError("Task model could not be imported.")

else:
    @dataclass(frozen=True)
    class KanbanColumn:
        key: str
        title: str
        predicate: Callable[[Task], bool]
        order: int = 0
        color: int = 0
        size: int = 2
        in_progress: bool = True
        on_hold: bool = False
        tooltip: str = ""

    def _is_backlog(task: Task) -> bool:
        return task.status in {Status.INIT}

    def _is_open(task: Task) -> bool:
        return task.status in { Status.OPEN,}

    def _is_active(task: Task) -> bool:
        return task.status in {Status.ACTIVE}

    def _is_ready(task: Task) -> bool:
        return task.status in {Status.READY}

    def _is_test(task: Task) -> bool:
        return task.status in {Status.TEST}

    def _is_done(task: Task) -> bool:
        return task.status in {Status.DONE}

    def _is_pending(task: Task) -> bool:
        return task.status in {Status.PENDING}

    def _is_closed(task: Task) -> bool:
        return task.status in {Status.CLOSED}


    @register("kanban")
    class Kanban(Organism):
        template_name = "kanban.html"
        js_file = "kanban.js"
        css_file = "kanban.css"

        # Column rules live here (as requested)
        COLUMNS: tuple[KanbanColumn, ...] = (
            KanbanColumn(Status.INIT, "Backlog", _is_backlog, order=0, color=0, size=2, in_progress=True, on_hold=False, tooltip="New initialized tasks need to be qualified."),
            KanbanColumn(Status.OPEN, "Open", _is_open, order=1, color=70, size=2, in_progress=True, tooltip="Open tasks that are ready to be worked on."),
            KanbanColumn(Status.ACTIVE, "Active", _is_active, order=2, color=10, size=2, in_progress=True, tooltip="Active tasks that are currently in progress."),
            KanbanColumn(Status.READY, "Ready", _is_ready, order=3, color=20, size=2, in_progress=True, tooltip="Ready tasks with satisfied requirements."),
            KanbanColumn(Status.TEST, "Test", _is_test, order=4, color=30, size=2, in_progress=True, tooltip="Tasks that are currently in QA."),
            KanbanColumn(Status.DONE, "Done", _is_done, order=5, color=80, size=2, in_progress=True, tooltip="Tasks that are completed by defintion of DONE."),
            KanbanColumn(Status.PENDING, "Pending", _is_pending, order=103, color=40, size=6, in_progress=False, on_hold=True, tooltip="Tasks that are on hold."),
            KanbanColumn(Status.CLOSED, "Archive", _is_closed, order=999, color=90, size=6,  in_progress=False, on_hold=True, tooltip="Tasks that are closed."),
        )


        def get_context_data(self, tasks: Iterable[Task], **kwargs) -> dict:
            tasks = list(tasks)

            # deterministic ordering inside each column
            tasks.sort(key=lambda t: (
                getattr(t, "priority", 999),
                getattr(t, "due_date", None) or getattr(t, "created_at", None),
                getattr(t, "id", 0),
            ))

            bucketed = []
            assigned_ids = set()

            for col in sorted(self.COLUMNS, key=lambda c: c.order):
                col_tasks = [t for t in tasks if col.predicate(t)]
                assigned_ids.update(getattr(t, "id", None) for t in col_tasks)
                bucketed.append({
                    "key": col.key,
                    "title": col.title,
                    "bg_color": (col.color-8),
                    "border_color": (col.color-2),
                    "tasks": col_tasks,
                    "in_progress": col.in_progress,
                    "on_hold": col.on_hold,
                    "tooltip": col.tooltip,
                })

            # fallback column for uncategorized tasks
            uncategorized = [t for t in tasks if getattr(t, "id", None) not in assigned_ids]
            if uncategorized:
                bucketed.append({"key": "other", "title": "Other", "tasks": uncategorized})
            pprint(bucketed)
            return {
                "columns": bucketed,
                "extra_class": kwargs.get("extra_class", ""),
                "column_class": kwargs.get("column_class", "opacity-75 hover-opacity-100"),
                "container_class": kwargs.get("container_class", ""),
                "card_class": kwargs.get("card_class", "bg-dark text-bg-dark hover-zoom shadow"),
                "fluid": kwargs.get("fluid", False),

                }