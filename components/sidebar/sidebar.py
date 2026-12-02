from ..base import Organism
from django_components import register


@register("sidebar")
class Sidebar(Organism):
    template_file = "sidebar.html"
    documentation = "A modular navbar component for domain wide navigation"
    css_file = "sidebar.css"
    js_file = "sidebar.js"

    class Defaults:
        extra_class = ""
        item_class = ""
      
    def get_template_data(self, args, kwargs, slots, context):
        return {
            "id": kwargs.get("id"),
            "slots": slots,
            "title": kwargs.get("title"),
            "items": kwargs.get("items"),
            "extra_class": kwargs.get("extra_class", self.Defaults.extra_class),
            "item_class": kwargs.get("item_class", self.Defaults.item_class),
            
        }
