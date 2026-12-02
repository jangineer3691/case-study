from ..base import Organism
from django_components import register


@register("navbar")
class Navbar(Organism):
    component_name = 'content-navbar'
    template_file = "navbar.html"
    documentation = "A modular navbar component for domain wide navigation"
    css_file = "navbar.css"

    class Defaults:
        id = "navbar_id"
        extra_class = ""
        navigation_class = "me-auto mb-2 mb-lg-0"
        items = [i for i in range(10)]
        search = True

        navigation = [
            {
                "label": "Home",
                "url": '#',
                "icon": "bi-house",
            },
            {
                "label": "Nav Item",
                "url": "#",
                "icon": "bi-file-earmark",
            },
            {
                "label": "Nav Item",
                "url": "#",
            },
            {
                "label": "Nav Item",
                "url": "#",
            }
            # Add more navigation items as needed
        ]


    def get_template_data(self, args, kwargs, slots, context):
        return {
            "id": kwargs.get("id"),
            "extra_class": kwargs.get("extra_class", self.Defaults.extra_class),
            "navigation_class": kwargs.get("navigation_class"),
            "item_class": kwargs.get("item_class"),
            "link_class": kwargs.get("link_class"),
            "dropdown_class": kwargs.get("dropdown_class"),
            "menu_class": kwargs.get("menu_class"),
            "domain": context.get("domain"),
            "navigation": context.get("navigation"),
            "menu": context.get("menu"),
            "slots": slots,
            "search": kwargs.get('search'),

        }
