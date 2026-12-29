

from core.forms.generic import build_generic_modelform
from .models import Feature

from django import forms

FeatureForm = build_generic_modelform(Feature)


class FilterKindForm(forms.Form):
    kind = forms.ChoiceField(
        choices=[("", "All"), *Feature._meta.get_field("kind").choices],
        required=False,
        label="Kind",
        widget=forms.Select(attrs={
            "class": "form-select",
            "onchange": "this.form.requestSubmit()",
        }),
    )


class FilterScaleForm(forms.Form):
    scale = forms.ChoiceField(
        choices=[("", "All"), *Feature._meta.get_field("scale").choices],
        required=False,
        label="Scale",
        widget=forms.Select(attrs={
            "class": "form-select",
            "onchange": "this.form.requestSubmit()",
        }),
    )

class FilterEngineeringForm(forms.Form):
    engineering = forms.ChoiceField(
        choices=[("", "All"), *Feature._meta.get_field("engineering").choices],
        required=False,
        label="Engineering",
        widget=forms.Select(attrs={
            "class": "form-select",
            "onchange": "this.form.requestSubmit()",
        }),
    )