from xml.dom.minidom import Document

from core.forms.generic import build_generic_modelform
from .models import Task

from django import forms

TaskForm = build_generic_modelform(Task)


class FilterKindForm(forms.Form):
    category = forms.ChoiceField(
        choices=[("", "All"), *Task._meta.get_field("kind").choices],
        required=False,
        label="Category",
        widget=forms.Select(attrs={
            "class": "form-select",
            "onchange": "this.form.requestSubmit()",
        }),
    )


class FilterPriorityForm(forms.Form):
    priority = forms.ChoiceField(
        choices=[("", "All"), *Task._meta.get_field("priority").choices],
        required=False,
        label="Priority",
        widget=forms.Select(attrs={
            "class": "form-select",
            "onchange": "this.form.requestSubmit()",
        }),
    )

class FilterComplexityForm(forms.Form):
    complexity = forms.ChoiceField(
        choices=[("", "All"), *Task._meta.get_field("complexity").choices],
        required=False,
        label="Complexity",
        widget=forms.Select(attrs={
            "class": "form-select",
            "onchange": "this.form.requestSubmit()",
        }),
    )