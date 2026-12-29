from turtle import title

from django.views.generic import TemplateView, View


from .mixins import NavigationMixIn, PageMixIn



from pprint import pp

class IndexView(PageMixIn, TemplateView):
    template_name = "index.html"
    title = "Index"
    color = 100

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context

class UsecaseView(NavigationMixIn, TemplateView):
    title = "Use Case"
    template_name = "content.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = self.title
        return context


class DataView(NavigationMixIn, TemplateView):
    title = "Data Life Cycle"
    template_name = "data.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = self.title
        return context



