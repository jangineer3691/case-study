from django.views.generic import TemplateView
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
# Create your views here.

from pprint import pprint as pp
import pandas as pd

from django.urls import reverse_lazy
from django.views.generic import ListView
from django.views.generic.edit import FormMixin

from utils.components import get_registry, get_components, get_component, describe_component
from .base import BaseView



class ComponentMixin(NavigationMixIn, ColorMixin, IconMixin):
    color = 10
    icon = "layout-wtf"
    title = "Layout"
    subtitle = "Components"
    components_all = get_components()   
    

class ComponentListView(BaseView, TemplateView):
    template_name = "grid.html"
    color = 10
    icon = "layout-wtf"
    title = "Layout"
    subtitle = "Components"
    components_all = get_components()
    
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.registry = get_registry()
        for c in self.components_all:
            c["url"] = reverse_lazy("cms:component-detail", kwargs={"slug": c["slug"]})
            c['icon'] = 'box'




    def get_components(self, query=""):
        components = self.components_all
        if query:
            components = [c for c in components if c["slug"] and query.lower() in c["slug"].lower()]
        return components

    def get_atoms(self, query=""):
        return [c for c in self.components_all if c["stereotype"] and c["stereotype"].lower() == "atom"]

    def get_molecules(self, query=""):
        return [c for c in self.components_all if c["stereotype"] and c["stereotype"].lower() == "molecule"]

    def get_organisms(self, query=""):
        return [c for c in self.components_all if c["stereotype"] and c["stereotype"].lower() == "organism"]

    def get_component_url(self):
        return reverse_lazy("cms:component-detail", kwargs={"slug": self.kwargs.get("slug")})


    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get("q", "")
        category = self.request.GET.get("category", "")
        context["title"] = self.title
        context["subtitle"] = self.subtitle
        context["registry"] = self.registry
        context["query"] = query
        context["category"] = category
        context["components"] = self.get_components(query)
        if category == "atom":
            context["components"] = self.get_atoms(query)
        elif category == "molecule":
            context["components"] = self.get_molecules(query)
        elif category == "organism":
            context["components"] = self.get_organisms(query)
        context["atoms"] = self.get_atoms(query)
        context["molecules"] = self.get_molecules(query)
        context["organisms"] = self.get_organisms(query)
        context["count"] = len(context["components"])
        pp(context)
        return context


class ComponentDetailView(ComponentMixin, TemplateView):
    template_name = "components/detail.html"
    subtitle = "Component"

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.registry = get_registry()
        self.slug = self.kwargs.get("slug")
        self.component = self.get_component()

    def get_component(self):
        return get_component(self.slug)

    def get_component_info(self):
        component = self.component
        info = {
            "name": component.__name__  ,
            "slug": self.slug,
            "classifier": component.__name__,
            "stereotype": component.Meta.stereotype if hasattr(component, "Meta") and hasattr(component.Meta, "stereotype") else None,
            "variant": getattr(component, 'variant', None),
        }
        return info

    def get_files(self):
        component = self.component
        files = {
            "template": component.template if hasattr(component, 'template') else None,
            "styles": component.css if hasattr(component, 'css') else None,
            "scripts": component.js if hasattr(component, 'js') else None,
        }
        return files

    def kwargs_dataframe(self) -> pd.DataFrame:
        sections = dict(describe_component(self.component)["blocks"])
        return pd.DataFrame(
            sections["Kwargs"],
            columns=["name", "type", "required", "default"],
        )

    def get_slots(self) -> list:
        section = dict(describe_component(self.component)["blocks"])
        return section.get("Slots", [])

    def get_template(self):
        component = self.component
        return component.template if hasattr(component, 'template') else None
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = self.title
        context["subtitle"] = self.subtitle
        context["registry"] = self.registry 
        context["component"] = self.component
        context["info"] = self.get_component_info()
        context["files"] = self.get_files()
        context['specs'] = describe_component(self.component)
        context['kwargs_dataframe'] = self.kwargs_dataframe()
        context['slots'] = self.get_slots()
        pp(context['kwargs_dataframe'])
        return context