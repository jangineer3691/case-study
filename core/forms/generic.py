from django import forms
from django.forms import modelform_factory
from django.db import models

EXCLUDED_FIELD_NAMES = {
    "id", "pk",
    "published_at", "created_at", "updated_at", "created_on", "updated_on",
}

def get_editable_field_names(model, exclude=None):
    if exclude is None:
        exclude = []
    field_names = []
    for f in model._meta.get_fields():
        if not getattr(f, "concrete", False):
            continue
        if not getattr(f, "editable", False):
            continue
        if getattr(f, "auto_created", False):
            continue
        if f.name in EXCLUDED_FIELD_NAMES:
            continue
        if f.name in exclude:
            continue
        field_names.append(f.name)
    return field_names

def _widget_for_model_field(db_field):
    # sensible defaults per field type
    if isinstance(db_field, (models.TextField,)):
        return forms.Textarea(attrs={"class": "form-control", "rows": 3})
    if isinstance(db_field, (models.DateField,)):
        return forms.DateInput(attrs={"class": "form-control", "type": "date"})
    if isinstance(db_field, (models.DateTimeField,)):
        return forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"})
    if isinstance(db_field, (models.TimeField,)):
        return forms.TimeInput(attrs={"class": "form-control", "type": "time"})
    if isinstance(db_field, (models.BooleanField,)):
        return forms.CheckboxInput(attrs={"class": "form-check-input"})
    if isinstance(db_field, (models.IntegerField, models.FloatField, models.DecimalField)):
        return forms.NumberInput(attrs={"class": "form-control"})
    if isinstance(db_field, (models.EmailField,)):
        return forms.EmailInput(attrs={"class": "form-control"})
    if isinstance(db_field, (models.URLField,)):
        return forms.URLInput(attrs={"class": "form-control"})
    if isinstance(db_field, (models.FileField, models.ImageField)):
        return forms.FileInput(attrs={"class": "form-control"})
    return forms.TextInput(attrs={"class": "form-control"})

def build_generic_modelform(model, exclude:list=None):
    fields = get_editable_field_names(model, exclude=exclude)
    widgets = {}
    for name in fields:
        db_field = model._meta.get_field(name)
        widgets[name] = _widget_for_model_field(db_field)

    FormCls = modelform_factory(model, fields=fields, widgets=widgets)

    # add bootstrap class to any widget not covered above (fallback)
    class BootstrapForm(FormCls):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            for bf in self.fields.values():
                existing = bf.widget.attrs.get("class", "")
                if isinstance(bf.widget, forms.CheckboxInput):
                    bf.widget.attrs["class"] = (existing + " form-check-input").strip()
                else:
                    bf.widget.attrs["class"] = (existing + " form-control").strip()

    return BootstrapForm