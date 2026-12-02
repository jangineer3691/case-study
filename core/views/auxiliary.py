from django.views.generic import TemplateView, View


from .mixins import PageMixIn

from utils.colors import load_colors_from_css
from utils.icons import get_bootstrap_icons

class ColorsView(PageMixIn, TemplateView):
    template_name = "colors.html"
    title = "Colors"
    page_title = "Color Palette"
    icon = "palette"
    color = 80


    def get_colors(self, query=""):
        query = query.strip().lower()
        return [
            color for color in load_colors_from_css()
            if not query or query in color["name"].lower()
        ]


    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get("q", "")
        context["colors"] = self.get_colors(query=query)
        context["query"] = query
        context["color"] = self.color
        context["title"] = self.title
        return context

class IconsView(PageMixIn, TemplateView):
    template_name = "icons.html"
    title = "Icons"
    page_title = "Icon Library"
    icon = "emoji-smile"
    color = 80

    def get_icons(self, query=""):
        query = query.strip().lower()
        return [
            {
                "name": icon[0],
                "css_class": "bi-" + icon[1] if len(icon) > 1 else "",
            }
            for icon in get_bootstrap_icons()
            if not query or query in icon[0].lower()
        ]

    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get("q", "")
        context["icons"] = self.get_icons(query=query)
        context["query"] = query
        context["color"] = self.color
        context["title"] = self.title
        return context