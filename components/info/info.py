from django_components import register, Default
from ..base import Molecule

@register("info")
class Info(Molecule):
    template_name = "info.html"
    css_file = "info.css"
    js_file = "info.js"

    class Defaults:
        extra_class = ""
        header_class = "text-color-91 font-monospace"
        row_class = "g-2"
        key_class = "text-muted"
        value_class = "text-color-40"
        divider_class = "border-color-40"

        info = {}


    def get_template_data(self, args, kwargs, slots, context):
        data = super().get_template_data(args, kwargs, slots, context) or {}
        data.update({
            "id": kwargs.get("id"),
            "title": kwargs.get("title"),
            "info": kwargs.get("info", self.Defaults.info),
            "extra_class": kwargs.get("extra_class", self.Defaults.extra_class),
            "header_class": kwargs.get("header_class", self.Defaults.header_class),
            "row_class": kwargs.get("row_class", self.Defaults.row_class),
            "key_class": kwargs.get("key_class", self.Defaults.key_class),
            "divider_class": kwargs.get("divider_class", self.Defaults.divider_class),
            "value_class": kwargs.get("value_class", self.Defaults.value_class),
            

        })

        #print(f"Detail component data: {data}")  # Debugging line
        return data