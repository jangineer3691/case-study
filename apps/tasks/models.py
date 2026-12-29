from django.db import models
from django.urls import reverse
from core.models.activity import Activity as AbstractActivity
# Create your models here.
import uuid

from utils.icons import ICONS 


class Status(models.IntegerChoices):
    """Enumeration of possible task statuses."""
    INIT = 1, 'initial'
    OPEN = 2, 'open'
    ACTIVE = 3, 'active'
    READY = 4, 'ready'
    TEST = 5, 'test'
    DONE = 6, 'done'
    PENDING = 7, 'pending'
    CLOSED = 8, 'closed'



class Kind(models.TextChoices):
    """Enumeration of possible task kinds."""
    TASK = 'task', 'Task'
    DEV = 'dev', 'Development'
    TEST = 'test', 'Testing'
    FEATURE = 'feature', 'Feature Engineering'
    BUG = 'bug', 'Bug Fix'
    RESEARCH = 'research', 'Research'
    DOC = 'doc', 'Documentation'
    ANALYSIS = 'analysis', 'Analysis'
    PLAN = 'plan', 'Planning'
    MISC = 'misc', 'Miscellaneous'

class Complexity(models.IntegerChoices):
    """Enumeration of possible task complexity levels."""
    MINIMAL = 1, 'minimal'
    SIMPLE = 2, 'simple'
    LOW = 3, 'low'
    MODERATE = 5, 'moderate'
    HIGH = 8, 'high'
    MAXIMAL = 13, 'maximal'


class Priority(models.IntegerChoices):
    """Enumeration of possible task priority levels."""
    LOWEST = 1, 'lowest'
    LOWER = 2, 'lower'
    MEDIUM = 3, 'medium'
    HIGHER = 4, 'higher'
    HIGHEST = 5, 'highest'

class Size(models.TextChoices):
    """Enumeration of possible task t-shirt sizes."""
    XS = 'xs', 'extra small'
    S = 's', 'small'
    M = 'm', 'medium'
    L = 'l', 'large'
    XL = 'xl', 'extra large'

class Task(AbstractActivity):
    """Model representing a task."""
    class Meta:
        verbose_name = "Task"
        verbose_name_plural = "Tasks"
        ordering = ["status"]

    summary = models.CharField(max_length=255, null=True, blank=True)
    status = models.IntegerField(choices=Status.choices, default=Status.INIT)
    kind = models.TextField(choices=Kind.choices, default=Kind.TASK)
    complexity = models.IntegerField(choices=Complexity.choices, default=Complexity.MINIMAL)
    priority = models.IntegerField(choices=Priority.choices, default=Priority.MEDIUM)
    size = models.CharField(max_length=10, choices=Size.choices, default=Size.M)
    icon = models.CharField(max_length=50, choices=ICONS, default='check-square')

    paused = models.BooleanField(default=False)
    blocked = models.BooleanField(default=False)
    blocker = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='blocked_tasks')
    scheduled = models.BooleanField(default=False)
    schedule = models.DateTimeField(null=True, blank=True)

    process = models.ForeignKey('processes.Process', null=True, blank=True, on_delete=models.SET_NULL, related_name='activities')
    
    @property
    def subtasks(self):
        return Task.objects.filter(parent=self)

    def _has_subtasks(self):
        return self._has_children()

    
    def get_absolute_url(self):
        """Return the absolute URL for the task."""
        return reverse("tasks:detail", kwargs={"pk": self.id})

    def get_update_url(self):
        """Return the URL for updating the task."""
        return reverse("tasks:update", kwargs={"pk": self.id})

    def get_delete_url(self):
        """Return the URL for deleting the task."""
        return reverse("tasks:delete", kwargs={"pk": self.id})

    def get_list_url(self):
        """Return the URL for listing all tasks."""
        return reverse("tasks:list")
    

    def pause(self):
        """Mark the task as paused."""
        self.paused = True
        self.save(update_fields=['paused'])

    def block(self):
        """Mark the task as blocked."""
        self.blocked = True
        self.save(update_fields=['blocked'])

    def pend(self):
        """Mark the task as pending."""
        self.pending = True
        self.save(update_fields=['pending'])

    def close(self):
        """Mark the task as closed."""
        self.closed = True
        self.save(update_fields=['closed'])


    def save(self, *args, **kwargs):
        
        self.blocked = False if self.blocker is None else True
        self.scheduled = False if self.schedule is None else True
        if self.blocked or self.paused or self.scheduled:
            self.status = Status.PENDING
       
        super().save(*args, **kwargs)

        