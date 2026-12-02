from ..base import Molecule
from django_components import register, Default

@register("text")
class Text(Molecule):

    template_file = "text.html"
    css_file = "text.css"
    js_file = "text.js"
    component_name = 'text'

    class Defaults:
        extra_class: str = ""
        text_class: str = "text-body"
        align: str = "left"

    def get_template_data(self, args, kwargs, slots, context):
        return {
            "slots": slots,
            "id": kwargs.get("id"),
            "title": kwargs.get("title"),
            "subtitle": kwargs.get("subtitle"),
            "text": kwargs.get("text"),
            "extra_class": kwargs.get("extra_class", self.Defaults.extra_class),
            "text_class": kwargs.get("text_class", self.Defaults.text_class),
            "align": kwargs.get("align", self.Defaults.align),
        }