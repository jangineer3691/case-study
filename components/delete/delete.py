from django_components import register, Default
from ..base import Molecule

@register("delete")
class Delete(Molecule):
    template_name = "delete.html"
    css_file = "delete.css"
    js_file = "delete.js"

    class Defaults:
        extra_class = ""
        header_class = "font-monospace"



    def get_object_fields(self, obj):
        data = []

        # DB fields
        for f in obj._meta.fields:
            name = f.name
            value = getattr(obj, name, None)
            data.append((name, value))

        # Simple @property values (safe subset)
        for name in dir(obj.__class__):
            attr = getattr(obj.__class__, name, None)
            if isinstance(attr, property) and not name.startswith("_"):
                try:
                    data.append((name, getattr(obj, name)))
                except Exception:
                    data.append((name, "<error>"))
        return data

    def get_template_data(self, args, kwargs, slots, context):
        data = super().get_template_data(args, kwargs, slots, context) or {}
        item = kwargs.get("item")
        if item:
            data.update({
                "item": item,
                "fields": self.get_object_fields(item),
            })
        data.update({
            "id": kwargs.get("id"),
            "extra_class": kwargs.get("extra_class", self.Defaults.extra_class),
            "header_class": kwargs.get("header_class", self.Defaults.header_class),
            "action_url": kwargs.get("action_url"),
            "title": kwargs.get("title"),
            "message": kwargs.get("message"),
            "object_name": kwargs.get("object_name"),
            "method": kwargs.get("method", "post").lower(),

        })

        print(f"Detail component data: {data}")  # Debugging line
        return data

class DeleteCard(Delete):
    template_name = "delete_card.html"

    class Defaults(Delete.Defaults):
        extra_class = ""
        header_class = "font-monospace"