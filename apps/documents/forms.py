# forms.py
from django import forms

from .models import Document
from core.forms.generic import build_generic_modelform

DocumentForm = build_generic_modelform(
    Document,
    exclude=['id','published_at', 'created_at', 'updated_at', 'icon', 'format']
)

class FilterKindForm(forms.Form):
    category = forms.ChoiceField(
        choices=[("", "All documents"), *Document._meta.get_field("kind").choices],
        required=False,
        label="Category",
        widget=forms.Select(attrs={
            "class": "form-select",
            "onchange": "this.form.requestSubmit()",
        }),
    )


class FilterFormatForm(forms.Form):
    type = forms.ChoiceField(
        choices=[("", "All types"), *Document._meta.get_field("format").choices],
        required=False,
        label="Type",
        widget=forms.Select(attrs={
            "class": "form-select",
            "onchange": "this.form.requestSubmit()",
        }),
    )

class UploadForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ["name", "file", "kind"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "file": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "kind": forms.Select(attrs={"class": "form-control"}),
        }
