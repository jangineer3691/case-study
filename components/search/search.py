from ..base import Molecule
from django_components import register

@register("search")
class Search(Molecule):
    template_file = "search.html"
    documentation = "A search molecule to display a search form."
    js_file = "search.js"
    css_file = "search.css"
    
    class Defaults:
        form_id: str = ""
        form_class: str = "search-form"
        input_class: str = "search-input"
        input_placeholder: str = "Search..."
        button_class: str = "btn-dark"

    def get_template_data(self, args, kwargs, slots, context):
        return {
            "form_id": kwargs.get("form_id"),
            "extra_class": kwargs.get("extra_class"),
            "input_class": kwargs.get("input_class"),
            "input_placeholder": kwargs.get("input_placeholder"),
            "button_class": kwargs.get("button_class"),
        }