from io import BytesIO


from django.shortcuts import render
from django.views.generic import TemplateView
from django.contrib import messages
from django.urls import reverse_lazy
from django.utils.functional import cached_property
from django.core.cache import cache
from apps.datasets.views import DEFAULT_DATASET
from django.utils.http import url_has_allowed_host_and_scheme


from core.models import usecase
from core.views.mixins import PageMixIn

from pprint import pprint as pp
# Create your views here.
from .content import CONTENT

# Service Components
from apps.datasets.services.loader import Loader
from apps.graphs.services import Visualizer
from apps.datasets.services.validation import Validation


# Utility Components
from apps.datasets.utils import summarize # Summary for dataset
from apps.features.utils import inspect_features, infer_types # Feature extraction utility

import plotly.express as px
import pandas as pd
import numpy as np

from apps.usecases.models import Usecase

from .activity import plot_activity_over_time
from .maps import plot_map

from .apps import UsecaseConfig as config

CACHE_KEY = "data"
CACHE_TIMEOUT = 60 * 60  # 1 hour


DATASET = {
    "name": "Data Science for Good",
    "description": "A Case Study focused on leveraging data science for social good with the purpose of measuring and monitoring social equity in law enforcement by executive agencies.",
    "provider": "kaggle",
    "slug": "data-science-for-good",
    "owner": "center-for-policing-equity",
    "handle": "center-for-policing-equity/data-science-for-good",
    "url": "https://www.kaggle.com/datasets/center-for-policing-equity/data-science-for-good",
}
FILE = {
    "name": "2F24-00013_UOF_2008-2017_prepped.csv",
    "path": "Dept_24-00013/24-00013_UOF_2008-2017_prepped.csv",
    "title": "Police Activity Protocols",
}


DATA_TYPES = {
    "INCIDENT_UNIQUE_IDENTIFIER": "object",
    "TYPE_OF_FORCE_USED": "category",
    "WEAPON_OR_TOOL_USED": "category",
    "REASON_FOR_FORCE": "category",
    "SUBJECT_AGE": "float",
    "SUBJECT_GENDER": "category",
    "SUBJECT_RACE": "category",
    "SUBJECT_INJURY": "category",
    "LOCATION_LATITUDE": "float",
    "LOCATION_LONGITUDE": "float",
    "LOCATION_DISTRICT": "category",
}
PARSE_DATES = ["INCIDENT_DATE", "INCIDENT_TIME"]

def set_usecase():
    from apps.usecases import registry
    registry.register(config.app_label)
    usecase = Usecase.objects.get(label=config.app_label)
    usecase.reference = "https://policingequity.org"
    usecase.save()
    return usecase

class IndexView(PageMixIn, TemplateView):
    template_name = "content.html"
    title = 'Usecase'
    page_title = "Usecase"
    color = 1
    icon = 'bullseye'
    content = CONTENT

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        from apps.usecases import registry
        registry.register(config.app_label)
        self.usecase = set_usecase()
        self.object = self.usecase

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = self.title
        context['sections'] = self.content['sections']
        context['content'] = self.content
        context['usecase'] = self.usecase
        context['external_link'] = self.usecase.reference
        context['object'] = self.object
        context['subtitle'] = self.usecase.name
        


        messages.info(self.request, f"Welcome to Usecase!")

        pp(context)
        return context


class BusinessView(PageMixIn, TemplateView):
    template_name = "business.html"
    title = 'Business'
    page_title = "Business"
    subtitle = "Process"
    color = 10
    icon = 'briefcase'
    content = CONTENT

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        from apps.usecases import registry
        registry.register(config.app_label)
        self.usecase = set_usecase()
        self.process = self.usecase.process
        self.object = self.process

    def get_process(self):
        """Return the process information for the business view."""
        return self.content.get('process', {})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['usecase'] = self.usecase
        context['process'] = self.process
        context['object'] = self.object
        context['subtitle'] = self.subtitle
        messages.info(self.request, f"Welcome to Business!")

        pp(context)
        return context




class DataView(PageMixIn, TemplateView):
    """
    Data View for kaggleHub dataset selected for case study.
    Usable without dataset selection or persistation of dataset metadata.
    Loading dataset from kaggleHub by handle and file path. 
    Delivering same information as DatasetDataView plus additional default handling for casestudy
    """
    title = "Data"
    page_title = "Dataset"
    template_name = 'data.html'
    color = 20
    icon = 'database'
    


    def setup(self, request, *args, **kwargs):
        """Setup the dataset default view by initializing source, handle, file path, and loading the data."""
        super().setup(request, *args, **kwargs)
        self.usecase = set_usecase()
        self.process = self.usecase.process
        from apps.datasets import registry

        slug = str(DATASET.get("slug"))
        registry.register(
            slug=slug,
            name = DATASET.get("name"), 
            provider = DATASET.get("provider"),
            description = DATASET.get("description"),
            owner = DATASET.get("owner"),
            handle = DATASET.get("handle"),
            url = DATASET.get("url"),
        )
        file_path = FILE.get('path')
        self.file_name = FILE.get('name')
        self.file_path = FILE.get('path')
        self.dataset = Loader.get(slug=slug)
        self.data = Loader.load(self.dataset, file_path=str(file_path))
        self.artifact = Loader.manifest(self.data, file_path=str(file_path))
        
        self.process.data.add(self.artifact)
        self.meta = self.get_metadata()
        self.summary = summarize(self.data)
        self.inspection = inspect_features(self.data)
    
    def manifest(self, file_path:str):
        artifact =  Loader.manifest(self.data, file_path=str(file_path))
        artifact.kind = self.artifact.Kind.RAW
        artifact.name


    def visualize(self):
        figure_occurrences = Validation.plot_occurrences(self.data)
        figure_completeness = Validation.plot_completeness(self.data)
        return {
            'graph_counts': Visualizer.render_graph(figure_occurrences),
            'graph_completeness': Visualizer.render_graph(figure_completeness)
        }
    
    def load(self, file_path: str):
        """Load data from dataset from kagglehub and return as a pandas DataFrame."""
        return Loader.load(self.dataset, file_path=file_path)

    def validate(self):
        self.validation, self.report = Validation.validate(self.data)
        self.valid = self.data.loc[self.report["valid_index"]] if "valid_index" in self.report else pd.DataFrame()
        self.invalid = self.data.loc[self.report["invalid_index"]] if "invalid_index" in self.report else pd.DataFrame()
        return self.validation, self.report, self.valid, self.invalid

    def actions(self):
        return [
            {
                'url': reverse_lazy("features:extract"),
                'label': 'Extract Features',
                'priority': 'primary',
                'icon': 'database-up',
                'tooltip': 'Feature Extraction',
            },

            {
                'url': reverse_lazy("datasets:validate"),
                'label': 'Validate',
                'priority': 'secondary',
                'icon': 'database-check',
                'tooltip': 'Data Validation',
            },
            {
                'url': "?clean=True",
                'label': 'Prepare',
                'priority': 'secondary',
                'icon': 'database-gear',
                'tooltip': 'Pre-Processing',
            },

        ]
    
    def get_metadata(self):
        """Retrieve metadata information for the dataset file."""
        return {
            'provider': self.dataset.provider,
            'owner': self.dataset.owner,
            'dataset': self.dataset,
            'file_name': str(self.file_name),
            'file_path': self.file_path,
            'size': self.data.memory_usage(deep=True).sum(),
            "shape": self.data.shape,
            "cols_count": self.data.shape[1],
            "rows_count": self.data.shape[0],
            "duplicate": str(int(self.data.duplicated().sum())),
            }

    def get_context_data(self, **kwargs):
        """Get context data for the default dataset view."""
        context = super().get_context_data(**kwargs)
        messages.info(self.request, f"Welcome to Data!")
        context['data'] = self.data
        context['owner'] = self.dataset.owner
        context['dataset'] = self.dataset
        context['summary'] = self.summary
        context['meta'] = self.meta
        context['inspection'] = self.inspection
        context['cache_key'] = CACHE_KEY
        context['external_link'] = self.dataset.source
        context['actions'] = self.actions if hasattr(self, 'actions') else None
        graphs = self.visualize() if hasattr(self, 'visualize') else None
        if graphs is not None:
            context.update(graphs)
        try:
            buffer = BytesIO()
            df = self.data
            df.to_parquet(buffer, index=False)
            cache.set(CACHE_KEY, buffer.getvalue(), CACHE_TIMEOUT)
            messages.success(self.request, "Dataset cached successfully.")
        except Exception as e:
            pp(f"Error caching dataset: {e}")
            messages.error(self.request, f"Error caching dataset: {e}")
       
        pp(context)
        return context

class ActivityView(PageMixIn, TemplateView):
    template_name = "activity.html"
    title = 'Activity'
    page_title = "Activity | Time Series"
    color = 40
    icon = 'activity'
    content = CONTENT
    

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.usecase = set_usecase()
        self.process = self.usecase.process
        self.dataset = Loader.get(DATASET["slug"])
        self.artifact = self.process.data.filter(kind="raw")[0]
        self.data = self.load_data()

    def load_data(self):
        df = Loader.load_artifact(self.artifact)
        df = df.astype(DATA_TYPES)
        # parse dates and times
        for col in PARSE_DATES:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")
        return df

    def visualize(self):
        fig = plot_activity_over_time(
            self.data,
            datetime_column="INCIDENT_DATE",
            category_column="TYPE_OF_FORCE_USED"
        )
        return fig
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['data'] = self.data
        fig = self.visualize()
        context['graph'] = Visualizer.render_graph(fig)

        messages.info(self.request, f"Welcome to Activity!")

        pp(context)
        return context

class CensusView(PageMixIn, TemplateView):
    template_name = "census.html"
    title = 'Census'
    page_title = "Census | Demographics"
    color = 5
    icon = 'users'

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.usecase = set_usecase()
        self.process = self.usecase.process
        self.dataset = Loader.get(DATASET["slug"])
        self.artifact = self.process.data.filter(kind="raw")[0]
        self.data = self.load_data()

    def load_data(self):
        df = Loader.load_artifact(self.artifact)
        df = df.astype(DATA_TYPES)
        # parse dates and times
        for col in PARSE_DATES:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")
        return df

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        messages.info(self.request, f"Welcome to Census!")

        pp(context)
        return context

class LocationView(PageMixIn, TemplateView):
    template_name = "location.html"
    title = 'Location'
    page_title = "Geo | Location"
    color = 60
    icon = 'map-pin'

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.usecase = set_usecase()
        self.process = self.usecase.process
        self.dataset = Loader.get(DATASET["slug"])
        self.artifact = self.process.data.filter(kind="raw")[0]
        self.data = self.load_data()


    def load_data(self):
        df = Loader.load_artifact(self.artifact)
        df = df.astype(DATA_TYPES)
        # parse dates and times
        for col in PARSE_DATES:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")
        return df

    def map(self):
        lat = "LOCATION_LATITUDE"
        lon = "LOCATION_LONGITUDE"


        df = self.data[
            self.data[lat].between(-90, 90)
            & self.data[lon].between(-180, 180)
            & self.data[lat].ne(0)
            & self.data[lon].ne(0)
            & self.data["INCIDENT_DATE"].notna()
        ].copy()

        if df.empty:
            raise ValueError("Invalid coordinates or missing year.")

        df["YEAR"] = df["INCIDENT_DATE"].dt.year
        df = df.sort_values("YEAR")

        fig = px.scatter_map(
            df,
            lat=lat,
            lon=lon,
            animation_frame="YEAR",
            hover_data={"INCIDENT_DATE": True, lat: ":.5f", lon: ":.5f"},
            center={"lat": df[lat].mean(), "lon": df[lon].mean()},
            zoom=11,
            height=800,
            map_style="open-street-map",
            #title="Map",
            color="LOCATION_DISTRICT",
            #color_discrete_sequence=px.colors.sequential.Viridis
        )

        fig.update_traces(marker=dict(size=8, opacity=0.6))
        fig.update_layout(
            hovermode="closest")

        return fig

    def plot_incident_per_district(self):
        counts = self.data["LOCATION_DISTRICT"].value_counts().rename_axis("LOCATION_DISTRICT").reset_index(name="counts")
        fig_bar_district = px.bar(
            counts,
            x="LOCATION_DISTRICT",
            y="counts",
            color="LOCATION_DISTRICT",
            labels={"x": "District", "y": "Number of Incidents"},
        )
        return fig_bar_district



    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["data"] = self.data
        map = self.map()
        context["map"] = Visualizer.render_graph(map)
        graph = self.plot_incident_per_district()
        context["graph_district"] = Visualizer.render_graph(graph)
        pp(context)
        return context
