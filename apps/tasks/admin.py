from django.contrib import admin

# Register your models here.
from .models import Task


class TaskInline(admin.TabularInline):
    model = Task
    fk_name = "parent"  # Replace "parent" with the actual ForeignKey field name in Task model that links to the parent task
    extra = 1

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('name', 'status', 'atomic')
    list_filter = ('status', 'atomic')
    inlines = [TaskInline]
