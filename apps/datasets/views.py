from re import sub
from io import BytesIO

from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import View, DetailView, ListView, TemplateView
from django.shortcuts import get_object_or_404
from django.contrib import messages
from django.urls import reverse
from django.core.cache import cache
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme


import os
from pathlib import Path
from data import meta
import numpy as np
import pandas as pd

from pprint import pprint as pp

from .models import Dataset, FileFormat, DataArtifact
from .services.loader import Loader
from .services.validation import Validation
from . import utils
from .graphs import build_treemap
from apps.graphs.services import Visualizer
from utils.graphs import create_bar_chart, render_graph
from utils.colors import load_colors_from_css    

from apps.features.utils import inspect_features
from core.views.mixins import PageMixIn
from urllib.parse import urlencode



df_colors = pd.DataFrame(load_colors_from_css())



DEFAULT_DATASET = {
    "handle": "center-for-policing-equity/data-science-for-good",
    "file_path": "Dept_24-00013/24-00013_UOF_2008-2017_prepped.csv",
}




class DataMixIn(PageMixIn):
    title = "Datasets"
    page_title = "Datasets"
    color = 20
    icon = "database"


class DatasetListView(DataMixIn, ListView):
    """View list of datasets available in the system"""
    template_name = "grid.html"
    context_object_name = "datasets"
    model = Dataset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['datasets'] = Dataset.objects.all()
        return context

# Create your views here.
class DatasetDetailView(DataMixIn, DetailView):
    """View details of dataset downloaded to local storage cache"""
    template_name = "dataset.html"
    context_object_name = "dataset"
    page_title = "Dataset"
    icon = "file-bar-graph"
    model = Dataset


    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.dataset = get_object_or_404(Dataset, pk=kwargs.get('pk'))
        self.object = self.dataset
        self.path = None

    def get_size(self, path):
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(path):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                if os.path.exists(fp):
                    total_size += os.path.getsize(fp)
        return total_size
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['meta_data'] = self.object._meta
        context['datasets'] = Dataset.objects.all()
        context['pk'] = self.object.pk
        

        try:
            path = Loader.download(self.object)
            messages.success(self.request, f"Dataset loaded successfully to cache.")
            context['path'] = path
            print(path)
            #context['treemap'] = Visualizer.render(treemap)

            size = self.get_size(path)
            root = path
            version = utils.get_version(path)
            print(f"version: {version}")
            
           
            
            filetree = utils.build_filetree(path)
            directories = utils.get_directories_from_tree(filetree)
            files = utils.get_files_from_tree(filetree)
            file_types = files.where(files['meta'] == False).groupby('extension').size().sort_values(ascending=False)
            
            files_count, dirs_count = utils.count_files_and_directories(filetree)
            categorized_files = utils.categorize_files_by_extension(filetree)
            grouped_files = utils.group_files_by_parent(filetree)

            file_bar = create_bar_chart(file_types.values, file_types.index)
            treemap = build_treemap(path)
        
            context.update({
                'size': size,
                'root': root,
                'version': version,
                'directories': directories,
                'files': files,
                'dirs_count': dirs_count,
                'files_count': files_count,
                'files_by_extension': categorized_files,
                'grouped_files': grouped_files,
                'filetree': filetree,
                'treemap': render_graph(treemap),
                'file_bar': render_graph(file_bar),
                'external_link': self.object.source,
                
                
            })
        except Exception as e:
            path = None
            print(f"Error loading dataset: {e}")
            messages.error(self.request, f"Error loading dataset: {e}") 
        # path = Loader.load(self.object)
        
        
        
        
        return context


class DatasetFileView(DataMixIn, DetailView):
    """View file from dataset file downloaded to local storage cache"""
    template_name = 'file.html'
    context_object_name = "dataset"
    page_title = "File"
    icon = 'file-earmark'
    model = Dataset

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.dataset = get_object_or_404(Dataset, pk=kwargs.get('pk'))
        self.object = self.dataset
        self.file_path = self.request.GET.get('path', '')
        self.root_path = Path(Loader.download(self.object))
        self.file_full_path = self.root_path / self.file_path
        self.path = None

    def get_file_format(self, file_path):
        return FileFormat(str(Path(file_path).suffix.lower().strip('.')))

    def get_metadata(self):
        def _file_format(file_path):
            return FileFormat(str(Path(file_path).suffix.lower().strip('.')))

        def _count_records(file_path):
            try:
                df = pd.read_csv(file_path)
                return len(df)
            except Exception as e:
                return None
        return {
            "dataset": str(self.object),
            'name': self.file_full_path.name,
            'size': self.file_full_path.stat().st_size,
            'file_path': self.file_path,
            'full_path': str(self.file_full_path),
            'extension': self.file_full_path.suffix.lower()[1:],
            'format': _file_format(self.file_full_path).label,
            'count': _count_records(self.file_full_path),
       
        }

    def split_columns(self,df):
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=["object", "category", "bool"]).columns.tolist()
        datetime_cols = []
        for col in df.columns:
            if "date" in col.lower() or "time" in col.lower():
                datetime_cols.append(col)
        return numeric_cols, categorical_cols, datetime_cols

    def get_data_url(self):
        url =  reverse('datasets:data', kwargs={'pk': self.object.pk})
        return f"{url}?{urlencode({'path': self.file_path})}"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Get file path from query parameter
        root_path = Path(Loader.download(self.object))
        file_full_path = root_path / self.file_path
        # Security check
        if not str(file_full_path.resolve()).startswith(str(root_path.resolve())):
            context['error'] = 'Invalid file path'
            return context
        
        if not file_full_path.exists():
            context['error'] = 'File not found'
            return context

        # File info
        meta = self.get_metadata()
        context['meta'] = meta
        context['data_url'] = self.get_data_url()
        context['subtitle'] = meta['name'].split('.')[0]
        context['file_name'] = file_full_path.name
        context['file_size'] = file_full_path.stat().st_size
        context['file_path'] = self.file_path
        context['root_path'] = root_path
        context['file_icon'] = f"filetype-{meta['extension']}"
        
        
        context['dataset_id'] = self.object.pk
        # Read file content
        try:
            with open(file_full_path, 'r', encoding='utf-8') as f:
                context['content'] = f.read()
        except:
            context['content'] = '[Binary file - cannot display]'

        if meta['extension'] == 'csv':
            try:
                df = pd.read_csv(file_full_path)
                pp(df.head())
                pp(df.info())
                summary = pd.DataFrame({
                    "count": df.count(),
                    "missing_count": df.isna().sum(),
                    "missing_pct": df.isna().mean().mul(100).round(2),
                    "unique": df.nunique(dropna=True),
                    "shape": df.shape,
                   
                })
                if summary.empty:
                    raise ValueError('Summary could not be generated')
                    
                #summary = summary.join(df.describe(include="all").T[["top", "freq"]], how="left")
                #pp(summary.head(10))
                context['data'] = df
                context['description'] = pd.DataFrame.describe(df, include='all').T
                context['summary'] = summary
                context['duplicates'] = int(df.duplicated().sum())
                missing = df.isna().mean().sort_values(ascending=False)
                
                context['missing'] = missing

            except Exception as e:
                context['data'] = None

        #pp(context)
        return context


class DatasetDataView(DataMixIn, DetailView):
    """View data from kaggleHub dataset file"""
    model = Dataset
    template_name = 'data.html'
    page_title = 'Data'
    icon = 'table'



    def setup(self, request, *args, **kwargs):
        """Setup the view by initializing dataset, file path, and related attributes."""
        super().setup(request, *args, **kwargs)
        self.dataset = get_object_or_404(Dataset, pk=kwargs.get('pk'))
        self.object = self.dataset
        self.file_path = self.request.GET.get('path', '')
        self.data = self.load_data()
        self.file_url = self.get_file_url()
        self.subtitle = self.file_path.split('/')[-1].split('.')[0]
        self.file_name = self.file_path.split('/')[-1]
        self.meta = self.get_metadata()
        self.description = self.describe()
        self.column_names = self.data.columns.tolist()
        self.summary = utils.summarize(self.data)
        self.inspection = inspect_features(self.data)
        
        self.path = None

    def get_metadata(self):
        """Retrieve metadata information for the dataset file."""
        return {
            "dataset": self.object,
            'name': str(self.file_name),
            'size': self.data.memory_usage(deep=True).sum(),
            "shape": self.data.shape,
            'file_path': self.file_path,
            "cols_count": self.data.shape[1],
            "rows_count": self.data.shape[0],
            "duplicate": str(int(self.data.duplicated().sum())),
            }
  

    def load_data(self):
        """Load the dataset file using the Loader utility."""
        return Loader.load(self.dataset, self.file_path)

    

    def get_file_url(self):
        """Generate the URL for accessing the dataset file."""
        url =  reverse('datasets:file', kwargs={'pk': self.object.pk})
        return f"{url}?{urlencode({'path': self.file_path})}"

    def describe(self):
        """Describe the dataset by providing data types, missing values, completeness, and summary statistics."""
        df = self.data
        result = pd.DataFrame({
            "dtype": df.dtypes.astype(str).to_list(),
            "missing": df.isna().sum(),
            "completeness": df.notna().mean().mul(100).round(2)
        })
        description = result.join(df.describe(include="all").T[["count", "top", "freq", "unique", ]], how="right")
        return description
    

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = self.object.name
        context['data'] = self.data
        context['meta'] = self.meta
        context['summary'] = self.summary
        context['inspection'] = self.inspection
        context['file_path'] = self.file_path
        context['file_url'] = self.file_url
        context['file_name'] = self.file_name

        figure_occurrences = Validation.plot_occurrences(self.data)
        figure_completeness = Validation.plot_completeness(self.data)
        context['graph_counts'] = render_graph(figure_occurrences)
        context['graph_completeness'] = render_graph(figure_completeness)
        pp(context['summary'])

        context["validation"] = self.request.session.get("dataset_validation")
        return context

@require_POST
def load_dataset(request):
    handle = DEFAULT_DATASET["handle"]
    file_path = request.POST.get("file_path", "")
    df = pd.DataFrame()
    try:
        print(f"Loading dataset from handle: {handle}, file path: {file_path}")
        df = Loader.load_kaggle_dataframe(handle, str(file_path))
    except Exception as e:
        pp(f"Error loading dataset: {e}")
    if df is not None and utils._is_header_row(df):
        pp("Secondary header row detected, updating DataFrame columns.")
        df = df[1:]
    
    buffer = BytesIO()
    df.to_parquet(buffer, index=False)
    cache.set('data', buffer.getvalue())
    next_url = request.POST.get("next", "")
    if url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(next_url)

    return redirect("datasets:list")


@require_POST
def validate_dataset(request):
    """Validate dataset currently stored in cache and store the results in the session."""
    next_url = request.POST.get("next", "")


    if not url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        next_url = "datasets:list"  # Safe fallback URL name.

    try:
        data = Loader.fetch_data()
        if data.empty:
            raise ValueError("No dataset found in cache.")
        # Run validation and store results in request.session ...
        validation, report = Validation.validate(data)
        # Convert these to JSON-serializable values if necessary.
        Loader.cache_data(validation, key='validation')
        messages.success(request, "Dataset validated successfully.")
    except Exception as e:
        pp(f"Error validating dataset: {e}")
        messages.error(request, f"Error validating dataset: {e}")
    return redirect(next_url)

class DatasetDefaultView(DataMixIn, TemplateView):
    """
    Default view for kaggleHub dataset selected for case study.
    Usable without dataset selection or persistation of dataset metadata.
    Loading dataset from kaggleHub by handle and file path. 
    Delivering same information as DatasetDataView plus additional default handling for casestudy
    """

    template_name = 'data.html'
    provider = "kaggleHub"
    url = "https://www.kaggle.com/datasets"
    owner = "center-for-policing-equity"
    slug = "data-science-for-good"
    dataset = DEFAULT_DATASET
    directory = "Dept_24-00013"
    file_name = "2F24-00013_UOF_2008-2017_prepped.csv"
    title = "Data"
    page_title = "Data"
    action = {
        'url': reverse_lazy("features:extract"),
        'label': 'Extract Features',
        'priority': 'primary',
        'icon': 'database-up',
        'tooltip': 'Feature Extraction',
        }

    def setup(self, request, *args, **kwargs):
        """Setup the dataset default view by initializing source, handle, file path, and loading the data."""
        super().setup(request, *args, **kwargs)
        self.source:str = f"{self.url}/{self.dataset['handle']}/{self.owner}/{self.slug}"
        self.handle = self.dataset["handle"]
        self.file_path = self.dataset["file_path"]
        self.data: pd.DataFrame = self.load()
        self.meta = self.get_metadata()
        self.summary = utils.summarize(self.data)
        self.inspection = inspect_features(self.data)

        

    def load(self):
        """Load data from dataset from kagglehub and return as a pandas DataFrame."""
        try:
            print(f"Loading dataset from handle: {self.handle}, file path: {self.file_path}")
            df = Loader.load_kaggle_dataframe(self.handle, self.file_path)
        except Exception as e:
            pp(f"Error loading dataset: {e}")
            return pd.DataFrame()
        if df is not None and utils._is_header_row(df):
            pp("Secondary header row detected, updating DataFrame columns.")
            return df[1:]
        return df

    def get_metadata(self):
        """Retrieve metadata information for the dataset file."""
        return {
            'provider': self.provider,
            'owner': self.owner,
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
        context['data'] = self.data
        context['owner'] = self.owner
        context['dataset'] = self.dataset
        context['summary'] = self.summary
        context['meta'] = self.meta
        context['inspection'] = self.inspection
        graph_counts = plot_completeness(self.data)
        graph_completeness = Visualizer.completeness_donut(self.data) if self.data is not None else None

        context['graph_counts'] = render_graph(graph_counts)
        context['graph_completeness'] = render_graph(graph_completeness)
        context['cache_key'] = CACHE_KEY
        context['external_link'] = self.source
        context['action_url'] = self.action['url'] if hasattr(self, 'action') else None
        context['action'] = self.action if hasattr(self, 'action') else None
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

    





class DatasetStatisticsView(DataMixIn, DetailView):
    """View statistics from kaggleHub dataset file"""
    model = Dataset
    template_name = 'features.html'
    page_title = 'Statistics'
    icon = 'list'

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.dataset = get_object_or_404(Dataset, pk=kwargs.get('pk'))
        self.object = self.dataset
        self.file_path = self.request.GET.get('path', '')
        self.path = None

    def load_data(self):
        return Loader.load(self.dataset, self.file_path)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        df = self.load_data()
        context['title'] = self.object.name
        context['data'] = df
        context['file_path'] = self.file_path
        return context