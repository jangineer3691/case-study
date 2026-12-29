
from django.shortcuts import get_object_or_404
from pprint import pp
from django.utils.http import url_has_allowed_host_and_scheme

from django.shortcuts import render,redirect
from django.views.generic import TemplateView, ListView, DetailView
from django.contrib import messages
from django.core.cache import cache
from django.views.decorators.http import require_POST
from django.utils.functional import cached_property

from io import BytesIO
import pandas as pd
from apps.datasets.views import DataMixIn
from apps.graphs.services import Visualizer
from apps.tasks.forms import TaskForm
from apps.terms.views import _back
import utils
from utils.colors import get_color_by_number, get_color_palette

from utils import features

from .models import Feature
from .utils import inspect_features, infer_types
from .services import FeatureExtraction
from .forms import FeatureForm, FilterKindForm, FilterScaleForm, FilterEngineeringForm

from core.views.mixins import PageMixIn


from string import ascii_letters


CACHE_KEY = 'data'

def _back(request, fallback, **kwargs):
    nxt = request.POST.get("next")
    if nxt and url_has_allowed_host_and_scheme(nxt, request.get_host()):
        return redirect(nxt)
    return redirect(fallback, **kwargs)




@require_POST
def feature_create(request):
    form = FeatureForm(request.POST, request.FILES)
    if form.is_valid():
        form.save()
        messages.success(request, "Feature created.")
    else:
        messages.error(request, "Please fix form errors.")
    return _back(request, "features:list")


@require_POST
def feature_update(request, pk):
    feature = get_object_or_404(Feature, pk=pk)
    form = FeatureForm(request.POST, request.FILES, instance=feature)
    if form.is_valid():
        form.save()
        messages.success(request, "Feature updated.")
    else:
        messages.error(request, "Please fix form errors.")
    return _back(request, "features:detail", pk=pk)



@require_POST
def feature_delete(request, pk):
    get_object_or_404(Feature, pk=pk).delete()
    messages.success(request, "Feature deleted.")
    return redirect("features:list")
    
# Create your views here.
class FeatureMixIn(PageMixIn):
    title = "Features"
    page_title = "Feature Engineering"
    color = 30
    color_hex = get_color_by_number(color+5)
    color_scale = get_color_palette(color)
    icon = "gear-wide-connected"
    model = Feature
    infer_data_types = True

    

    

    

class FeatureListView(FeatureMixIn, ListView):
    template_name = 'grid.html'
    page_title = 'Features'
    context_object_name = 'features'
    

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.query = self.request.GET.get("q", "").strip()

    @cached_property
    def filters(self):
        return {
            "kind": FilterKindForm(self.request.GET),
            "scale": FilterScaleForm(self.request.GET),
            "engineering": FilterEngineeringForm(self.request.GET),
        }

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.query:
            letter = self.query[0]
            if letter not in ascii_letters:
                return queryset.none()
            queryset = queryset.filter(
                name__icontains=letter
                )

        for field, form in self.filters.items():
            if field not in self.request.GET:
                continue
            if not form.is_valid():
                return queryset.none()
            value = form.cleaned_data.get(field)
            if value:
                queryset = queryset.filter(**{field: value})

        return queryset



    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filters'] = self.filters

        return context   

    
class FeatureDetailView(FeatureMixIn, DetailView):
    """View features from currently loaded dataset"""
    template_name = 'feature.html'
    page_title = 'Feature'

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        
        self.object = self.get_object() if hasattr(self, 'get_object') else None
        self.feature = self.object if self.object is not None else None
        self.subtitle = self.feature.name if self.feature is not None else None
    
    def get_features(self):
        """Get features for the currently loaded dataset."""

        return self.inspection[self.inspection["kind"] != "identifier"]["name"].tolist() if self.inspection is not None else []

    def get_records(self):
        """Get records for the currently loaded feature."""
        self.records = self.data[self.feature.name] if self.feature is not None else None
        if self.feature.is_numerical:
            self.records = pd.to_numeric(self.records, errors="coerce")

        return self.records
    
    def plot_feature(self):
        """Get features with graph representations."""
        if self.feature is None:
            return {}
        if self.feature.is_categorical:
            graph_primary = Visualizer.figure_bar(self.data, self.feature.name)
            graph_primary.update_traces(marker_color=self.color_scale)
            graph_secondary = Visualizer.plot_pie(self.data, self.feature.name)
            graph_secondary.update_traces(
                marker=dict(colors=self.color_scale),
                selector=dict(type="pie"),
            )
            
            #graph_secondary.update_traces(marker_color=self.color_scale)
        elif self.feature.is_numerical:
                
            graph_primary = Visualizer.plot_hist(self.data, self.feature.name)
            graph_secondary = Visualizer.plot_box(self.data, self.feature.name)
            graph_secondary.update_traces(marker_color=self.color_hex, selector=dict(type="box"))
            graph_primary.update_traces(marker_color=self.color_hex, selector=dict(type="histogram"))
        
        
        return graph_primary, graph_secondary

    def get_meta(self):
        """Get meta information for the currently loaded dataset."""
        return {

        }

    def dispatch(self, request, *args, **kwargs):
        self.cache_key = CACHE_KEY
        cached_data = cache.get(self.cache_key)

        if cached_data is None:
            messages.error(request, "Cached dataset not found. Please load it again.")
            return redirect("features:list")

        self.data = pd.read_parquet(BytesIO(cached_data))
        self.inspection = inspect_features(self.data)
        messages.success(request, "Dataset loaded successfully.")
        if self.infer_data_types:
            self.data = infer_types(self.data, self.inspection)
            messages.info(request, "Data types inferred successfully.")

        self.meta = self.get_meta()
        return super().dispatch(request, *args, **kwargs)

    def describe(self):
        """Get descriptive statistics for the currently loaded feature."""
        records = self.get_records()
        if records is not None:
            return records.describe().to_dict()
        return None
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cache_key'] = CACHE_KEY
        context['data'] = self.data
        context['inspection'] = self.inspection
        context['description'] = self.describe()
        context['meta'] = self.get_meta()
        
        graph_primary, graph_secondary = self.plot_feature()
        context['graph_primary'] = Visualizer.render_graph(graph_primary) if graph_primary is not None else None
        context['graph_secondary'] = Visualizer.render_graph(graph_secondary) if graph_secondary is not None else None
        print("DESCRIPTION")
        pp(context['description'])
        try:
            features = self.get_features()
            #context['features'] = features
        except Exception as e:
            pp(f"Error extracting features: {e}")
        #pp("context['description']: ", context['description'])
        return context


@require_POST
def features_extract(request):
    cached_data = cache.get(CACHE_KEY)
    if cached_data is None:
        messages.error(request, "Cached dataset not found.")
        return redirect("features:list")  # Adjust URL name

    data = pd.read_parquet(BytesIO(cached_data))
    created, _ = FeatureExtraction.extract(data, dataset="policing_equity", file_path="policing_equity.parquet")

    messages.success(request, f"Created {len(created)} features.")
    return redirect("features:list")

def explore_features(data, inspection):
    features = {}
    for _, feature in inspection.iterrows():
        if feature["kind"] == 'categorical':
            features[feature["name"]] = {
                'graph_a': Visualizer.render_graph(Visualizer.plot_bar(data, feature["name"])),
                'graph_b': Visualizer.render_graph(Visualizer.plot_pie(data, feature["name"]))
            }
        else:
            features[feature["name"]] = {
                'graph_a': Visualizer.render_graph(Visualizer.plot_hist(data, feature["name"])),
                'graph_b': Visualizer.render_graph(Visualizer.plot_box(data, feature["name"]))
            }
    return features


"""
    def get_meta(self):
        return {
            "cache_key": self.cache_key,
            "last_url": self.request.META.get('HTTP_REFERER', ''),
            "features": self.inspection[self.inspection["kind"] != "identifier"]["name"].tolist() if self.inspection is not None else [],
            "categorical": self.inspection[self.inspection["kind"] == "categorical"]["name"].tolist() if self.inspection is not None else [],
            "numerical": self.inspection[self.inspection["kind"] == "numerical"]["name"].tolist() if self.inspection is not None else [],
            "time": self.inspection[self.inspection["kind"] == "datetime"]["name"].tolist() if self.inspection is not None else [],
            "binary": self.inspection[self.inspection["kind"] == "boolean"]["name"].tolist() if self.inspection is not None else [],
            "geo": self.inspection[self.inspection["kind"] == "geospatial"]["name"].tolist() if self.inspection is not None else [],
            "features_count": len(self.inspection[self.inspection["kind"] != "identifier"]) if self.inspection is not None else 0,
            "categorical_count": len(self.inspection[self.inspection["kind"] == "categorical"]) if self.inspection is not None else 0,
            "numerical_count": len(self.inspection[self.inspection["kind"] == "numerical"]) if self.inspection is not None else 0,
            "time_count": len(self.inspection[self.inspection["kind"] == "datetime"]) if self.inspection is not None else 0,
            "binary_count": len(self.inspection[self.inspection["kind"] == "boolean"]) if self.inspection is not None else 0,
            "geo_count": len(self.inspection[self.inspection["kind"] == "geospatial"]) if self.inspection is not None else 0
        }

"""
