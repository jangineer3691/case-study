from django_components import register, Default
from ..base import Molecule

@register("form")
class Form(Molecule):
    template_name = "form.html"
    css_file = "form.css"
    js_file = "form.js"

    class Defaults:
        extra_class = "bg-transparent border-0"
        header_class = "font-monospace"
        group_class = ""
        method = "post"
        cancel = True
        button_text = "Save"


    def get_template_data(self, args, kwargs, slots, context):
        data = super().get_template_data(args, kwargs, slots, context) or {}
        

       
        data.update({
            "slots": slots,
            "id": kwargs.get("id"),
            "action": kwargs.get("action"),
            "next": kwargs.get("next"),
            "content_type": kwargs.get("content_type"),
            "label": kwargs.get("label"),
            "item": kwargs.get("item"),
            "method": kwargs.get("form_method", self.Defaults.method),
            "extra_class": kwargs.get("extra_class", self.Defaults.extra_class),
            "header_class": kwargs.get("header_class", self.Defaults.header_class),
            "group_class": kwargs.get("group_class", self.Defaults.group_class),
            "cancel": kwargs.get("cancel", self.Defaults.cancel),
            "button_text": kwargs.get("button_text", self.Defaults.button_text),
            
        })

        if "form" in kwargs:
            print("Class From")
            form = kwargs.get("form")
            data["form"] = form
            data["fields"] = form.fields
        else:
            print("Custom Form")
        # print(f"Form component data: {data}")  # Debugging line
        return data

@register("content-form-card")
class FormCard(Form):
    template_name = "form_card.html"

    class Defaults(Default):
        component_name = 'content-form-card'
        extra_class = ""
        header_class = "font-monospace"
        method = "post"

@register("content-form-modal")
class FormModal(Form):
    template_name = "form_modal.html"

    class Defaults(Default):
        component_name = 'content-form-modal'
        extra_class = ""
        header_class = "font-monospace"
        method = "post"

    def get_template_data(self, args, kwargs, slots, context):
        data = super().get_template_data(args, kwargs, slots, context)
        return data

